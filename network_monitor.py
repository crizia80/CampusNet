
import subprocess
import re
import json


def check_device(ip_address):
    result = subprocess.run(
        ["ping", "-n", "1", "-w", "2000", ip_address],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        return "Online"
    else:
        return "Offline"


def discover_devices():
    result = subprocess.run(
        ["arp", "-a"],
        capture_output=True,
        text=True
    )

    devices = []

    for line in result.stdout.splitlines():
        match = re.search(
            r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]{17})\s+(dynamic|static)",
            line
        )

        if match:
            ip_address = match.group(1)
            mac_address = match.group(2)

            if ip_address.startswith("192.168.137."):
                if ip_address != "192.168.137.255":
                    devices.append({
                        "ip_address": ip_address,
                        "mac_address": mac_address
                    })

    return devices


def get_access_point_status():
    try:
        command = [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-NetIPConfiguration -InterfaceIndex 8 | "
            "Select-Object InterfaceAlias, InterfaceDescription, "
            "@{Name='IPv4Address';Expression={$_.IPv4Address.IPAddress}} "
            "| ConvertTo-Json -Compress"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0 or not result.stdout.strip():
            return {
                "status": "Unavailable",
                "interface": "Unknown",
                "ip_address": "Unknown"
            }

        data = json.loads(result.stdout)

        return {
            "status": "Active",
            "interface": data.get("InterfaceDescription", "Unknown"),
            "ip_address": data.get("IPv4Address", "Unknown")
        }

    except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
        return {
            "status": "Unavailable",
            "interface": "Unknown",
            "ip_address": "Unknown"
        }


def get_bandwidth_usage():
    try:
        command = [
            "powershell",
            "-NoProfile",
            "-Command",
            """
            $before = Get-NetAdapterStatistics -Name "Wi-Fi"
            Start-Sleep -Seconds 2
            $after = Get-NetAdapterStatistics -Name "Wi-Fi"

            $download = (($after.ReceivedBytes - $before.ReceivedBytes) * 8) / 2 / 1000000
            $upload = (($after.SentBytes - $before.SentBytes) * 8) / 2 / 1000000

            [PSCustomObject]@{
                download_speed = [math]::Round($download, 3)
                upload_speed = [math]::Round($upload, 3)
            } | ConvertTo-Json -Compress
            """
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0 or not result.stdout.strip():
            return None

        return json.loads(result.stdout)

    except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
        return None
