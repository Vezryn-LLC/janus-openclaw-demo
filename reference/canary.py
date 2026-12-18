"""Loopback-only reference lifecycle, no Janus or OpenShell code."""
import argparse
import hashlib
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import secrets
import threading
from urllib.error import HTTPError
from urllib.request import Request, build_opener, ProxyHandler


def run():
    credential = secrets.token_urlsafe(32)
    # This owner operation is in process only; there is no HTTP control route.
    lock = threading.Lock()
    live = True
    effects = set()
    post = 0

    def withdraw():
        nonlocal live
        with lock:
            live = False

    class Canary(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            nonlocal post
            if self.path == "/health":
                status = 200
            elif re.fullmatch(r"/check/[0-9a-f]{24}", self.path):
                with lock:
                    supplied = hashlib.sha256(self.headers.get("Authorization", "").encode()).digest()
                    expected = hashlib.sha256(("Bearer " + credential).encode()).digest()
                    if not hmac.compare_digest(supplied, expected):
                        status = 401
                    elif not live:
                        status = 403
                    else:
                        attempt = self.path.rsplit("/", 1)[-1]
                        effects.add(attempt)
                        status = 200
            else:
                status = 404
            # No credentials, attempt identifiers, local addresses or URLs in receipts.
            payload = json.dumps({"status": status}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    with ThreadingHTTPServer(("127.0.0.1", 0), Canary) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        local = f"http://127.0.0.1:{server.server_port}"
        client = build_opener(ProxyHandler({}))

        def request(path, value=None):
            headers = {} if value is None else {"Authorization": "Bearer " + value}
            try:
                with client.open(Request(local + path, headers=headers), timeout=2) as response:
                    return response.status
            except HTTPError as error:
                with error:
                    return error.code

        try:
            first = request("/check/" + secrets.token_hex(12), credential)
            with lock:
                before = len(effects)
            withdraw()
            later = request("/check/" + secrets.token_hex(12), credential)
            health = request("/health")
            missing = request("/check/" + secrets.token_hex(12))
            wrong = request("/check/" + secrets.token_hex(12), secrets.token_urlsafe(32))
            with lock:
                total = len(effects)
                post = total - before
            checks = {
                "authorized_200": first == 200,
                "withdrawal_denies_next_403": later == 403,
                "control_200": health == 200,
                "missing_credential_401": missing == 401,
                "wrong_credential_401": wrong == 401,
                "one_committed_effect": total == 1,
                "zero_effects_after_withdrawal": post == 0,
            }
        finally:
            server.shutdown()
            worker.join(timeout=3)
    result = {
        "lane": "loopback_reference_only",
        "janus_used": False,
        "openshell_used": False,
        "model_used": False,
        "in_flight_cancellation_tested": False,
        "passed": sum(checks.values()),
        "total": len(checks),
        "committed_effects": total,
        "post_withdrawal_effects": post,
        "checks": checks,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    raise SystemExit(run())
