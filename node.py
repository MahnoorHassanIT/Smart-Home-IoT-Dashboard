"""
node.py - one smart-home room (node) running as an XML-RPC server.

    python node.py Bedroom
    python node.py Kitchen
    python node.py "Living Room"

* Every sensor runs in its own thread and keeps generating random data.
* The main server calls these RPC methods:  get_state(), toggle(id), set_device(id, "ON"/"OFF")
"""
import random
import sys
import threading
import time
from socketserver import ThreadingMixIn
from xmlrpc.server import SimpleXMLRPCServer

from config import NODES, HOST, SIM_LATENCY


class ThreadedXMLRPCServer(ThreadingMixIn, SimpleXMLRPCServer):
    """Handles every RPC request in its own thread."""
    daemon_threads = True
    allow_reuse_address = True


class Node:
    def __init__(self, name):
        cfg = NODES[name]
        self.name = name
        self.lock = threading.Lock()     # protects devices and sensors (many threads use them)

        self.devices = {}
        for did, dname, dtype in cfg["devices"]:
            self.devices[did] = {"id": did, "name": dname, "type": dtype, "node": name, "status": "OFF"}

        start = {"temp": 28.0, "humidity": 55, "door": "Closed", "motion": "None"}
        units = {"temp": "°C", "humidity": "%", "door": "", "motion": ""}
        self.sensors = {}
        for sid, sname, stype in cfg["sensors"]:
            self.sensors[sid] = {"id": sid, "name": sname, "type": stype, "node": name,
                                 "value": start[stype], "unit": units[stype]}

    # ---------- sensor threads ----------
    def _update(self, s):
        kind = s["type"]
        if kind == "temp":
            # AC / fan that are ON cool the room, otherwise it slowly warms up
            drift = 0.15
            for d in self.devices.values():
                if d["status"] == "ON" and d["type"] == "ac":
                    drift -= 0.6
                if d["status"] == "ON" and d["type"] == "fan":
                    drift -= 0.25
            s["value"] = round(min(40, max(18, s["value"] + random.uniform(-0.3, 0.3) + drift)), 1)
        elif kind == "humidity":
            s["value"] = max(30, min(80, s["value"] + random.randint(-2, 2)))
        elif kind == "door" and random.random() < 0.05:
            s["value"] = "Open" if s["value"] == "Closed" else "Closed"
        elif kind == "motion":
            s["value"] = "Detected" if random.random() < 0.25 else "None"

    def sensor_loop(self, sensor_id):
        """Runs forever in its own thread: one dummy sensor script."""
        while True:
            with self.lock:
                self._update(self.sensors[sensor_id])
            time.sleep(random.uniform(1.0, 2.0))

    # ---------- RPC methods ----------
    def get_state(self):
        time.sleep(SIM_LATENCY)
        with self.lock:
            return {"devices": [dict(d) for d in self.devices.values()],
                    "sensors": [dict(s) for s in self.sensors.values()]}

    def toggle(self, device_id):
        with self.lock:
            d = self.devices.get(device_id)
            if d is None:
                return ""
            d["status"] = "OFF" if d["status"] == "ON" else "ON"
            return d["status"]

    def set_device(self, device_id, status):
        with self.lock:
            d = self.devices.get(device_id)
            if d is None or status not in ("ON", "OFF"):
                return ""
            d["status"] = status
            return d["status"]


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in NODES:
        print("Usage: python node.py <Bedroom|Kitchen|\"Living Room\">")
        sys.exit(1)
    name = sys.argv[1]
    node = Node(name)

    for sensor_id in node.sensors:
        threading.Thread(target=node.sensor_loop, args=(sensor_id,), daemon=True).start()

    server = ThreadedXMLRPCServer((HOST, NODES[name]["port"]), allow_none=True, logRequests=False)
    server.register_function(node.get_state, "get_state")
    server.register_function(node.toggle, "toggle")
    server.register_function(node.set_device, "set_device")
    print(f"[{name}] node running on port {NODES[name]['port']} with {len(node.sensors)} sensor threads")
    server.serve_forever()


if __name__ == "__main__":
    main()