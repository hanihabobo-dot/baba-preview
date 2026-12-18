#!/usr/bin/env python3
"""Look at the built preview on this computer, at the addresses GitHub Pages uses.

    python3 src/serve.py [port]        # http://localhost:8123/baba-preview/

Only this computer can open it. Pages answer without .html, a missing address gets 404.html, and the preview password
is not asked for (the password script is left out of the pages as they are sent; the files keep it).
"""
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
BASE = "/baba-preview/"
GATE = re.compile(rb"<script>(?:if\(!BLF_MOVED\))?try\{if\(localStorage\.getItem\('blf-preview'\).*?</script>\n?", re.S)
HIDDEN = {"src", ".git", ".github"}


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".avif": "image/avif", ".webp": "image/webp",
                      ".woff2": "font/woff2", ".js": "text/javascript", ".svg": "image/svg+xml"}

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        if path in ("/", BASE.rstrip("/")):
            return self.redirect(BASE)
        target = (ROOT / path[len(BASE):]).resolve() if path.startswith(BASE) else None
        parts = target.relative_to(ROOT).parts if target and (target == ROOT or ROOT in target.parents) else None
        if parts is None or (parts and (parts[0] in HIDDEN or parts[0].startswith("."))):
            return self.answer(ROOT / "404.html", 404)
        if target.is_dir():
            if not path.endswith("/"):
                return self.redirect(path + "/")
            target = target / "index.html"
        elif not target.is_file() and not path.endswith("/"):
            target = target.with_name(target.name + ".html")
        if not target.is_file():
            return self.answer(ROOT / "404.html", 404)
        return self.answer(target, 200)

    def redirect(self, to):
        self.send_response(302)
        self.send_header("Location", to)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def answer(self, file, status):
        body = file.read_bytes()
        kind = self.guess_type(str(file))
        if file.suffix == ".html":
            body, kind = GATE.sub(b"", body), "text/html; charset=utf-8"
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8123
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"http://localhost:{port}{BASE}  (Ctrl+C stops it)", flush=True)
    server.serve_forever()
