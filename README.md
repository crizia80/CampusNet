# CampusNet – Network Monitoring System

## 1. Project Overview

CampusNet is a web-based network monitoring system developed to monitor devices connected to a local Wi-Fi network and display network information through a simple dashboard.

The system provides information about connected devices, access points, bandwidth usage, and network activity.

## 2. Project Objectives

The objectives of CampusNet are:

- To monitor devices connected to a local Wi-Fi network.
- To display network information in a user-friendly dashboard.
- To monitor network traffic and bandwidth usage.
- To provide basic device management and network monitoring features.
- To store device information using a MySQL database.

## 3. Main Features

- **Dashboard:** Displays an overview of network conditions and statistics.
- **Users:** Provides a page to view user information.
- **Access Points:** Displays access point information and connection status.
- **Bandwidth Monitoring:** Measures network download and upload traffic.
- **Device Management:** Displays detected and registered network devices.
- **Network Monitoring:** Checks device availability and network status.
- **Reports:** Provides network information for monitoring purposes.

## 4. Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript
- Windows Network Monitoring Commands

## 5. System Requirements

- Windows Operating System
- Python 3.x
- MySQL Server
- Visual Studio Code
- Git

## 6. Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/crizia80/CampusNet.git
   ```

2. Open the project folder:

   ```bash
   cd CampusNet
   ```

3. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

4. Activate the virtual environment:

   ```bash
   venv\Scripts\activate
   ```

5. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

6. Configure the MySQL database connection in `database.py` according to your local MySQL settings.

7. Make sure the `campusnet_db` database is available in MySQL.

## 7. How to Run

Run the Flask application using:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 8. Project Team

| No. | Name | Student ID |
|---|---|---|
| 1 | Karmila Aulia Djbran | 012202600066 |
| 2 | Queen Evelyne Rambi | 01220260075 |
| 3 | Crizia Ribeiro Nunes | 001202400235 |

## 9. Repository

GitHub: https://github.com/crizia80/CampusNet

---

**CampusNet – Network Monitoring System**  
Developed as an academic project.
