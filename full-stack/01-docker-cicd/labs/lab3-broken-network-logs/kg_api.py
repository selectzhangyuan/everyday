import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        # 故意不传 flush=True：用于演示未设 PYTHONUNBUFFERED=1 时 docker compose logs 看不到输出！
        print(f"[kg-api] Received GET {self.path} from {self.address_string()}")
        if self.path == "/health":
            self._send_json(200, {"service": "kg-api", "status": "ok"})
            return
        if self.path.startswith("/query"):
            self._send_json(
                200,
                {
                    "service": "kg-api",
                    "result": [
                        {"entity": "Diabetes", "relation": "has_symptom", "target": "Thirst"}
                    ],
                },
            )
            return
        self._send_json(404, {"error": "not found"})

    def log_message(self, fmt: str, *args) -> None:
        # 禁用默认 stderr 输出，让 stdout 缓冲问题更直观地复现
        return


if __name__ == "__main__":
    host = os.getenv("BIND_HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8001"))
    print(f"[kg-api] Listening on {host}:{port}")
    HTTPServer((host, port), Handler).serve_forever()
