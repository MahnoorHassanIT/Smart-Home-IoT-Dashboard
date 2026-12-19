"""run_all.py - starts the 3 nodes and then the main server with one command."""
import subprocess
import sys
import time

from config import NODES

procs = [subprocess.Popen([sys.executable, "node.py", name]) for name in NODES]
time.sleep(1.5)                      # give the nodes a moment to start
try:
    subprocess.call([sys.executable, "server.py"])
finally:
    for p in procs:
        p.terminate()