"""
server.py - main server (RPC client + web server)

    dashboard3d.html  <--HTTP-->  server.py  <--XML-RPC-->  node.py (Bedroom / Kitchen / Living Room)

Start the three nodes first (or just run  python run_all.py), then:
    python server.py   ->  open http://127.0.0.1:5000
"""
import os
import socket
import sqlite3
import threading
import time
import xmlrpc.client
from datetime import datetime

from flask import Flask, jsonify, send_from_directory

from config import NODES, HOST

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "smarthome.db")
socket.setdefaulttimeout(3)          # do not wait forever if a node is down

app = Flask(__name__)

# ---------- SQLite activity log ----------
db = sqlite3.connect(DB_FILE, check_same_thread=False)
db_lock = threading.Lock()
db.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, time TEXT, message TEXT)")
db.commit()


def log(message):
    with db_lock:
        db.execute("INSERT INTO logs (time, message) VALUES (?, ?)",
                   (datetime.now().strftime("%H:%M:%S"), message))
        db.commit()


def recent_logs(limit=30):
    with db_lock:
        rows = db.execute("SELECT time, message FROM logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [{"time": t, "message": m} for t, m in rows]


# ---------- RPC helpers ----------
DEVICE_OWNER = {}                    # device id -> (node name, device name)
for node_name, cfg in NODES.items():
    for did, dname, _ in cfg["devices"]:
        DEVICE_OWNER[did] = (node_name, dname)


def rpc(node_name):
    # a new proxy for every call, because ServerProxy is not thread safe
    return xmlrpc.client.ServerProxy(f"http://{HOST}:{NODES[node_name]['port']}", allow_none=True)


def fetch_node(name, results):
    try:
        results[name] = rpc(name).get_state()
    except Exception:
        results[name] = None          # node is offline


def fetch_all_sequential():
    results = {}
    for name in NODES:
        fetch_node(name, results)
    return results


def fetch_all_parallel():
    results = {}
    threads = [threading.Thread(target=fetch_node, args=(name, results)) for name in NODES]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results


# ---------- Routes ----------
@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "dashboard3d.html")


@app.route("/api/state")
def api_state():
    results = fetch_all_parallel()
    devices, sensors, offline = [], [], []
    for name in NODES:
        data = results.get(name)
        if data is None:
            offline.append(name)
            continue
        devices += data["devices"]
        sensors += data["sensors"]
    devices.sort(key=lambda d: d["id"])
    sensors.sort(key=lambda s: s["id"])
    return jsonify({"devices": devices, "sensors": sensors, "logs": recent_logs(), "offline": offline})


@app.route("/api/toggle/<int:device_id>", methods=["POST"])
def api_toggle(device_id):
    owner = DEVICE_OWNER.get(device_id)
    if owner is None:
        return jsonify({"error": "device not found"}), 404
    node_name, device_name = owner
    try:
        status = rpc(node_name).toggle(device_id)      # remote command to the node
    except Exception:
        return jsonify({"error": node_name + " node is offline"}), 503
    log(f"{device_name} turned {status}")
    return jsonify({"id": device_id, "status": status})


@app.route("/api/benchmark")
def api_benchmark():
    """Sequential vs parallel RPC calls to all nodes (use this for the report graph)."""
    start = time.time()
    fetch_all_sequential()
    sequential = time.time() - start

    start = time.time()
    fetch_all_parallel()
    parallel = time.time() - start

    return jsonify({"nodes": len(NODES),
                    "sequential_seconds": round(sequential, 2),
                    "parallel_seconds": round(parallel, 2),
                    "speedup": round(sequential / parallel, 2)})


if __name__ == "__main__":
    app.run(host=HOST, port=5000, debug=False, threaded=True)