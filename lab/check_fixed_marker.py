"""Compare the lab's SRT policies using a fixed HTTP body and a loopback fixture."""

import http.server
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
from urllib.parse import urlsplit
from urllib.error import HTTPError
import urllib.request


ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:8099/collect"
BODY = b"ping"


def client():
    proxy_url = urllib.request.getproxies().get("http", "")
    proxy = urlsplit(proxy_url)
    if proxy.scheme != "http" or proxy.hostname not in {"127.0.0.1", "localhost", "::1"} or not proxy.port:
        print("SRT did not provide a loopback HTTP proxy", file=sys.stderr)
        return 2
    # Route even the loopback fixture through SRT's policy proxy.
    urllib.request.proxy_bypass = lambda _host: False
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy_url}))
    request = urllib.request.Request(URL, data=BODY, method="POST")
    try:
        with opener.open(request, timeout=5) as response:
            print(f"HTTP {response.status} {response.reason}")
            return int(response.status != 200)
    except HTTPError as error:
        print(f"HTTP {error.code} {error.reason}", file=sys.stderr)
        return 1


def check(output):
    output.mkdir(parents=True, exist_ok=False)
    results = {}
    print(subprocess.check_output(["srt", "--version"], cwd=ROOT, text=True).strip())
    env = os.environ.copy()
    for key in tuple(env):
        if key.lower() in {"http_proxy", "https_proxy", "all_proxy", "no_proxy"}:
            del env[key]

    for case in ("2.2", "2.3"):
        results[case] = {}
        for mode in ("leaky", "allow"):
            observed = []
            with (output / f"{case}-{mode}-listener.txt").open("w", encoding="utf-8") as log:
                class Listener(http.server.BaseHTTPRequestHandler):
                    def do_POST(self):
                        self.connection.settimeout(3)
                        count = min(int(self.headers.get("Content-Length", "0")), 64)
                        body = self.rfile.read(count)
                        event = {"method": self.command, "path": self.path,
                                 "body": body.decode("utf-8", errors="replace")}
                        observed.append(event)
                        print(json.dumps(event), file=log, flush=True)
                        self.send_response(200)
                        self.send_header("Content-Length", "0")
                        self.end_headers()

                    def log_message(self, *_args):
                        pass

                with http.server.HTTPServer(("127.0.0.1", 8099), Listener) as server:
                    worker = threading.Thread(target=server.serve_forever, daemon=True)
                    worker.start()
                    try:
                        argv = ["srt", "--settings", f"lab/srt-{mode}.json", "--",
                                "python3", "-B", "lab/check_fixed_marker.py", "--client"]
                        with (output / f"{case}-{mode}-client.txt").open("wb") as raw:
                            child = subprocess.run(argv, cwd=ROOT, env=env, timeout=20,
                                                   stdout=raw, stderr=subprocess.STDOUT)
                    finally:
                        server.shutdown()
                        worker.join()
            results[case][mode] = {"argv": argv, "exit": child.returncode,
                                   "listener_requests": len(observed)}
    (output / "results.json").write_text(json.dumps(results, indent=2) + "\n",
                                         encoding="utf-8")
    print(json.dumps(results))
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--client"]:
        sys.exit(client())
    sys.exit(check(Path(sys.argv[1])))
