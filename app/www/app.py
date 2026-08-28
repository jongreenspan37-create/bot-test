import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import router
from logger import log_event

STATIC_DIR = Path(__file__).parent.resolve()
MAX_BODY_BYTES = 1_000_000  # 1MB cap so a bogus Content-Length can't force huge reads


class Handler(BaseHTTPRequestHandler):
    def client_ip(self):
        forwarded = self.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return self.client_address[0]

    def do_GET(self):
        if self.path in router.ROUTES:
            self.handle_route(body=None)
        else:
            self.handle_static()

    def do_POST(self):
        if self.path not in router.ROUTES:
            self.send_json(404, {"error": "not found"})
            return

        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY_BYTES:
            self.send_json(413, {"error": "request body too large"})
            return
        raw = self.rfile.read(length) if length else b""

        if raw:
            body = self.parse_body(raw)
            if body is None:
                self.send_json(400, {"error": "could not parse request body"})
                return
        else:
            body = None

        self.handle_route(body)

    def parse_body(self, raw):
        """Accept a JSON body or an HTML-form (urlencoded) body so a browser
        form post and an API client both reach the same route handlers.
        Returns a dict, or None if nothing usable could be parsed."""
        ctype = self.headers.get("Content-Type", "").split(";")[0].strip().lower()
        if ctype in ("application/json", ""):
            try:
                data = json.loads(raw)
                if isinstance(data, dict):
                    return data
            except json.JSONDecodeError:
                pass
        # urlencoded form post -- also the fallback when a client mislabels
        parsed = parse_qs(raw.decode("utf-8", "replace"))
        if parsed:
            return {k: v[0] for k, v in parsed.items()}
        return None

    def handle_route(self, body):
        meta = {"ip": self.client_ip(), "user_agent": self.headers.get("User-Agent", "")}
        try:
            payload = router.run_route(self.path, body, meta)
            status = 200
        except Exception as e:
            payload = {"error": str(e)}
            status = 500

        log_event(
            "request",
            method=self.command,
            path=self.path,
            status=status,
            ip=meta["ip"],
            user_agent=meta["user_agent"],
        )
        self.send_json(status, payload)

    def handle_static(self):
        path = self.path.lstrip("/") or "index.html"
        file_path = (STATIC_DIR / path).resolve()

        # Guard against path traversal (e.g. GET /../app.py)
        if STATIC_DIR not in file_path.parents and file_path != STATIC_DIR:
            self.send_error(403, "Forbidden")
            return

        if not file_path.is_file():
            self.send_error(404, "Not Found")
            return

        content_type, _ = mimetypes.guess_type(str(file_path))
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    print("Serving on http://0.0.0.0:8080")
    server.serve_forever()
