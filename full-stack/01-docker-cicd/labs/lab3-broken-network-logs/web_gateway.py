import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

KG_API_URL = os.getenv("KG_API_URL", "http://kg-api:8001").rstrip("/")


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        print(f"[web-gateway] Received GET {self.path} from {self.address_string()}")
        if self.path == "/health":
            self._send_json(200, {"service": "web-gateway", "status": "ok"})
            return

        if self.path.startswith("/search"):
            target = f"{KG_API_URL}/query"
            try:
                with urllib.request.urlopen(target, timeout=3) as resp:
                    upstream = json.loads(resp.read().decode("utf-8"))
                self._send_json(200, {"gateway": "ok", "upstream_url": target, "data": upstream})
            except Exception as exc:
                print(f"[web-gateway] ERROR calling {target}: {exc}")
                self._send_json(
                    502,
                    {
                        "gateway": "error",
                        "upstream_url": target,
                        "detail": str(exc),
                    },
                )
            return

        self._send_json(200, {"service": "web-gateway", "try": ["/health", "/search"]})

    def log_message(self, fmt: str, *args) -> None:
        return


if __name__ == "__main__":
    host = os.getenv("BIND_HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    print(f"[web-gateway] Listening on {host}:{port}, upstream={KG_API_URL}")
    HTTPServer((host, port), Handler).serve_forever()
