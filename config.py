"""
config.py - shared settings for the nodes and the main server.
Each room is one node (a separate XML-RPC server on its own port).
Format:  devices = (id, name, type)   sensors = (id, name, type)
"""
HOST = "127.0.0.1"
SIM_LATENCY = 0.4      # seconds a node takes to answer get_state (simulates a slow IoT device / network)

NODES = {
    "Bedroom": {
        "port": 8001,
        "devices": [(1, "Bedroom Light", "light"), (2, "Bedroom Fan", "fan")],
        "sensors": [(101, "Temperature", "temp")],
    },
    "Kitchen": {
        "port": 8002,
        "devices": [(3, "Kitchen Light", "light"), (4, "Kitchen AC", "ac")],
        "sensors": [(105, "Temperature", "temp"), (102, "Humidity", "humidity")],
    },
    "Living Room": {
        "port": 8003,
        "devices": [(5, "Living Room Light", "light"), (6, "Living Room Fan", "fan")],
        "sensors": [(106, "Temperature", "temp"), (103, "Door", "door"), (104, "Motion", "motion")],
    },
}