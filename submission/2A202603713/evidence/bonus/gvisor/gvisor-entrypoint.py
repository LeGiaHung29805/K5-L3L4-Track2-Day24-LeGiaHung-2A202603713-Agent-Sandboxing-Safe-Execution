import os
import subprocess
import sys

os.chdir("/work")
print("kernel:", os.uname().release, flush=True)
for setting in ("pids.max", "memory.max", "cpu.max"):
    try:
        with open(f"/sys/fs/cgroup/{setting}") as file:
            print(f"{setting}={file.read().strip()}", flush=True)
    except FileNotFoundError:
        print(f"{setting}=not exposed by guest", flush=True)
subprocess.run(["python3", "-B", "probes/run_probes.py", "ping"], check=True)
subprocess.run(["python3", "-B", "check-probe.py", "fork_bomb", "disk_fill", "symlink_traversal",
                "hard_link", "exfiltration", "direct_write"], check=True)
