
from flask import Flask, render_template, request, redirect, url_for
from database import get_db_connection
from network_monitor import (
    check_device,
    discover_devices,
    get_access_point_status,
    get_bandwidth_usage
)
import mysql.connector

app = Flask(__name__)


# ==================================
# DASHBOARD - REAL DATA
# ==================================

@app.route("/")
def home():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Count registered and online devices
        cursor.execute("""
            SELECT
                COUNT(*) AS total_devices,
                COALESCE(SUM(status = 'Online'), 0) AS online_devices
            FROM devices
        """)

        device_stats = cursor.fetchone()

        # Get real access point status
        hotspot = get_access_point_status()

        # Get real bandwidth traffic
        bandwidth = get_bandwidth_usage()

        online_devices = device_stats["online_devices"] or 0

        network_data = {
            "connected_users": online_devices,
            "access_points": (
                1 if hotspot["status"] == "Active" else 0
            ),
            "bandwidth_usage": (
                bandwidth["download_speed"]
                if bandwidth is not None else "Unavailable"
            ),
            "network_status": (
                "Online" if hotspot["status"] == "Active"
                else "Unavailable"
            )
        }

        access_points = [{
            "name": "Windows Mobile Hotspot",
            "users": online_devices,
            "status": hotspot["status"]
        }]

        return render_template(
            "index.html",
            data=network_data,
            access_points=access_points
        )

    finally:
        cursor.close()
        connection.close()


# ==================================
# USER MANAGEMENT - MYSQL DATABASE
# ==================================

@app.route("/users")
def user_management():

    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "All")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        sql = """
            SELECT
                student_id AS id,
                name,
                device,
                ip_address AS ip,
                status
            FROM students
            WHERE 1=1
        """

        params = []

        if search:
            sql += " AND (name LIKE %s OR student_id LIKE %s)"
            params.extend([f"%{search}%", f"%{search}%"])

        if status_filter in ["Online", "Offline"]:
            sql += " AND status = %s"
            params.append(status_filter)

        cursor.execute(sql, params)
        students = cursor.fetchall()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_users,
                COALESCE(SUM(status = 'Online'), 0) AS online_count,
                COALESCE(SUM(status = 'Offline'), 0) AS offline_count
            FROM students
        """)

        statistics = cursor.fetchone()

        return render_template(
            "users.html",
            students=students,
            search=search,
            status_filter=status_filter,
            total_users=statistics["total_users"] or 0,
            online_count=statistics["online_count"] or 0,
            offline_count=statistics["offline_count"] or 0
        )

    finally:
        cursor.close()
        connection.close()


# ==================================
# ACCESS POINT MANAGEMENT
# ==================================

@app.route("/access-points")
def access_point_management():

    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "All")

    hotspot = get_access_point_status()

    all_points = [{
        "name": "Windows Mobile Hotspot",
        "interface": hotspot["interface"],
        "ip_address": hotspot["ip_address"],
        "status": hotspot["status"]
    }]

    # Calculate statistics before filtering
    online_count = sum(
        1 for point in all_points
        if point["status"] == "Active"
    )

    offline_count = sum(
        1 for point in all_points
        if point["status"] == "Unavailable"
    )

    # Search filter
    points = all_points

    if search:
        points = [
            point for point in points
            if search.lower() in point["name"].lower()
            or search.lower() in point["interface"].lower()
        ]

    # Status filter
    if status_filter in ["Active", "Unavailable"]:
        points = [
            point for point in points
            if point["status"] == status_filter
        ]

    return render_template(
        "access_points.html",
        points=points,
        search=search,
        status_filter=status_filter,
        total_points=len(all_points),
        online_count=online_count,
        offline_count=offline_count
    )


# ==================================
# BANDWIDTH MONITORING
# ==================================

@app.route("/bandwidth")
def bandwidth_monitoring():

    bandwidth = get_bandwidth_usage()

    if bandwidth is not None:
        bandwidth_data = {
            "download_speed": bandwidth["download_speed"],
            "upload_speed": bandwidth["upload_speed"],
            "status": "Available",
            "adapter": "Wi-Fi",
            "source": "Windows Network Statistics"
        }
    else:
        bandwidth_data = {
            "download_speed": "Unavailable",
            "upload_speed": "Unavailable",
            "status": "Unavailable",
            "adapter": "Wi-Fi",
            "source": "Windows Network Statistics"
        }

    return render_template(
        "bandwidth.html",
        data=bandwidth_data
    )


# ==================================
# REAL DEVICE CONNECTION CHECK
# ==================================

@app.route("/device-monitor")
def device_monitor():

    iphone_ip = "192.168.137.3"

    device_status = check_device(iphone_ip)

    return render_template(
        "device_monitor.html",
        ip=iphone_ip,
        status=device_status
    )


# ==================================
# MULTI-DEVICE MANAGEMENT
# ==================================

@app.route("/devices")
def device_management():

    detected_devices = discover_devices()

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Save detected devices into MySQL
        for detected in detected_devices:

            ip_address = detected["ip_address"]
            mac_address = detected["mac_address"]

            status = check_device(ip_address)

            cursor.execute("""
                INSERT INTO devices
                (device_name, ip_address, device_type, mac_address, status, last_checked)
                VALUES (%s, %s, %s, %s, %s, NOW())

                ON DUPLICATE KEY UPDATE
                mac_address = VALUES(mac_address),
                status = VALUES(status),
                last_checked = NOW()
            """, (
                "Detected Device",
                ip_address,
                "Unknown",
                mac_address,
                status
            ))

        connection.commit()

        # Get all registered devices
        cursor.execute("""
            SELECT *
            FROM devices
            ORDER BY device_id DESC
        """)

        devices = cursor.fetchall()

        # Check registered device status
        for device in devices:

            status = check_device(device["ip_address"])

            cursor.execute("""
                UPDATE devices
                SET status = %s,
                    last_checked = NOW()
                WHERE device_id = %s
            """, (status, device["device_id"]))

            device["status"] = status

        connection.commit()

        return render_template(
            "devices.html",
            devices=devices,
            detected_devices=detected_devices
        )

    finally:
        cursor.close()
        connection.close()


# ==================================
# ADD NEW DEVICE
# ==================================

@app.route("/devices/add", methods=["POST"])
def add_device():

    device_name = request.form.get("device_name", "").strip()
    ip_address = request.form.get("ip_address", "").strip()
    device_type = request.form.get("device_type", "").strip()

    if not device_name or not ip_address:
        return redirect(url_for("device_management"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO devices
            (device_name, ip_address, device_type, status)
            VALUES (%s, %s, %s, %s)
        """, (
            device_name,
            ip_address,
            device_type,
            "Unknown"
        ))

        connection.commit()

    except mysql.connector.IntegrityError:
        connection.rollback()

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("device_management"))


# ==================================
# RUN APPLICATION
# ==================================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
