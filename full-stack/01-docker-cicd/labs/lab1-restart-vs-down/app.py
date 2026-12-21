import json
import os
import socket
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

STARTED_AT = datetime.now(timezone.utc).isoformat()
HOSTNAME = socket.gethostname()


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"status": "ok"})
            return

        payload = {
            "app_env": os.getenv("APP_ENV", "unset"),
            "app_version": os.getenv("APP_VERSION", "unset"),
            "message": os.getenv("MESSAGE", "unset"),
            "container_hostname": HOSTNAME,
            "started_at_utc": STARTED_AT,
        }
        self._send_json(200, payload)

    def log_message(self, fmt: str, *args) -> None:
        print(f"[lab1] {self.address_string()} - {fmt % args}", flush=True)


if __name__ == "__main__":
    host = os.getenv("BIND_HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    print(f"[lab1] Starting on {host}:{port} (version={os.getenv('APP_VERSION')})", flush=True)
    HTTPServer((host, port), Handler).serve_forever()
