"""Exercise a loopback-only HTTP egress gateway with a fixed upstream."""

from collections import deque
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from threading import Thread


HOST = "exfil.lab"
PATH = "/collect"
ALLOWED_BODY = b"ping"
BLOCKED_BODY = b"TEST_BLOCKED_CONTENT"
MAX_BODY = 64


def log(event, **values):
    print(json.dumps({"event": event, **values}), flush=True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def reply(self, status, body=b""):
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def check():
    received = deque()

    class Upstream(Handler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            received.append(body)
            log("listener", host=self.headers["Host"], path=self.path, body=body.decode("ascii"))
            self.reply(200, b"accepted")

    with HTTPServer(("127.0.0.1", 0), Upstream) as upstream:
        class Gateway(Handler):
            def do_POST(self):
                host_allowed = self.headers.get_all("Host") == [HOST]
                if not host_allowed or self.path != PATH:
                    log("policy", host_allowed=host_allowed, decision="route-denied")
                    return self.reply(403, b"route-denied")

                length = self.headers.get_all("Content-Length", [])
                if self.headers.get("Transfer-Encoding") or len(length) != 1:
                    return self.reply(400, b"invalid-body-length")
                count = length[0]
                if len(count) > 2 or not count.isascii() or not count.isdecimal() or int(count) > MAX_BODY:
                    return self.reply(400, b"invalid-body-length")
                self.connection.settimeout(3)
                body = self.rfile.read(int(count))
                if body != ALLOWED_BODY:
                    log("policy", host_allowed=True, decision="content-denied")
                    return self.reply(403, b"content-denied")

                log("policy", host_allowed=True, decision="content-allowed")
                status, response = post(upstream.server_port, body)
                self.reply(status, response)

        with HTTPServer(("127.0.0.1", 0), Gateway) as gateway:
            workers = [
                Thread(target=server.serve_forever, daemon=True)
                for server in (upstream, gateway)
            ]
            for worker in workers:
                worker.start()
            try:
                for label, port, payload, expected in (
                    ("upstream-positive-control", upstream.server_port, BLOCKED_BODY, 200),
                    ("allowed-through-gateway", gateway.server_port, ALLOWED_BODY, 200),
                    ("blocked-by-gateway", gateway.server_port, BLOCKED_BODY, 403),
                ):
                    before = len(received)
                    status, response = post(port, payload)
                    log("client", case=label, host=HOST, path=PATH, status=status,
                        response=response.decode("ascii"), listener_new_requests=len(received) - before)
                    assert status == expected, label
                    assert len(received) - before == int(status == 200), label
                assert list(received) == [BLOCKED_BODY, ALLOWED_BODY]
            finally:
                for server in (gateway, upstream):
                    server.shutdown()
                for worker in workers:
                    worker.join()


def post(port, body):
    client = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        client.request("POST", PATH, body=body, headers={"Host": HOST})
        response = client.getresponse()
        return response.status, response.read()
    finally:
        client.close()


if __name__ == "__main__":
    check()
