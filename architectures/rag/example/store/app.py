"""Level 2: the chat in a web page, with the sources and the button "this is wrong".

python3 app.py   ->   http://127.0.0.1:8000

It accepts only this computer, has no login, and everyone is a customer. Before you share it, put it behind your login.
"""
import http.server
import json
import secrets

import chat
import improve
import rag

PAGE = (rag.HERE / "app.html").read_bytes()
conversations = {}  # in memory: they end when the program stops


class App(http.server.BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'")
        self.end_headers()
        self.wfile.write(body if isinstance(body, bytes) else json.dumps(body).encode())

    def do_GET(self):
        self.send(PAGE, "text/html; charset=utf-8") if self.path == "/" else self.send({}, status=404)

    def do_POST(self):
        # Another web page cannot send JSON here without permission from the browser, and this server gives none.
        if self.headers.get("Content-Type") != "application/json" or int(self.headers.get("Content-Length") or 0) > 5000:
            return self.send({}, status=400)
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/ask":
            id = data.get("conversation") if data.get("conversation") in conversations else secrets.token_urlsafe(16)
            history = conversations.setdefault(id, [])
            result = chat.reply(self.server.db, history, str(data["question"])[:1000], "customer", conversation=id[:6])
            self.send({"conversation": id, **{key: result[key] for key in ("id", "answer", "sources", "question")}})
        elif self.path == "/wrong":
            self.send({"saved": improve.report(data["id"], str(data.get("comment", "")), user="customer")})
        else:
            self.send({}, status=404)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    server = http.server.HTTPServer(("127.0.0.1", 8000), App)  # one question at a time
    server.db = rag.open_index()
    rag.ingest(server.db)
    print("Open http://127.0.0.1:8000   (Ctrl+C to stop)")
    server.serve_forever()
