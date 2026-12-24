import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from tools.paper_map import build_map

PAGE = Path("web/index.html")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.reply(PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/map":
            self.reply(json.dumps(build_map()).encode(), "application/json")
        else:
            self.send_error(404)

    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000 (press Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()