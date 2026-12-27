"""Builds the web pages and shows them on this computer: python3 site/serve.py [port]. Ctrl+C stops it.
The lessons need a server: a browser does not load their modules from a file. The one of `python3 -m http.server` keeps only five connections waiting, and these pages ask for more files at once."""
import functools
import http.server
import pathlib
import subprocess
import sys

SITE = pathlib.Path(__file__).resolve().parent


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".woff2": "font/woff2", ".webmanifest": "application/manifest+json"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    subprocess.run([sys.executable, SITE / "build.py"], check=True)
    print(f"Open http://127.0.0.1:{PORT}/", flush=True)
    try:
        Server(("127.0.0.1", PORT), functools.partial(Handler, directory=SITE.parent / "_site")).serve_forever()
    except KeyboardInterrupt:
        pass
