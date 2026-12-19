# Smart Home IoT Dashboard

## Project Overview
Smart Home IoT Dashboard is a distributed smart home management system developed using Python, XML-RPC, and Multithreading. It allows users to monitor and control smart home devices through a web-based dashboard.

The system provides remote device management, sensor monitoring, and communication between distributed nodes.

## Technologies Used
- Python
- Flask
- XML-RPC
- Multithreading
- HTML5
- CSS3
- JavaScript
- SQLite Database

## Main Features
- Smart Light ON/OFF Control
- Smart Fan ON/OFF Control
- Air Conditioner Control
- Temperature Monitoring
- Humidity Monitoring
- Real-Time Sensor Updates
- Distributed Node Communication
- XML-RPC Remote Procedure Calls
- Multithreading for Concurrent Operations
- 3D Smart Home Dashboard

## Project Files

| File | Description |
|---|---|
| config.py | Project configuration |
| server.py | Main server implementation |
| node.py | Smart home node functionality |
| run_all.py | Runs the complete system |
| dashboard3d.html | Web-based dashboard |
| smarthome.db | SQLite database |

## Installation Requirements

1. Install Python 3.x.
2. Download or clone this repository.
3. Open the project folder in VS Code.
4. Install the required dependencies.

```bash
pip install flask
```

Install any additional dependencies required by the project.

## How to Run

Open the terminal in the project directory and execute:

```bash
python run_all.py
```

If the project uses separate server and node processes, follow the execution sequence configured in `run_all.py`.

Open the dashboard in your browser using the local address displayed by the server.

## Project Architecture

The system uses distributed nodes to manage smart home devices. XML-RPC enables remote communication, while multithreading supports concurrent operations. The dashboard provides an interface for monitoring and controlling devices.

## Group Members

1. Mahnoor Hassan

## Academic Project

Developed as a Semester Project for Parallel and Distributed Computing (PDC).
