import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import agent_v7

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.getenv("PORT", "8000"))


class ChatHandler(BaseHTTPRequestHandler):
    def send_text(self, status, body, content_type):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path not in ("/", "/index.html"):
            self.send_text(404, "Not found", "text/plain; charset=utf-8")
            return
        try:
            with open(os.path.join(BASE_DIR, "index.html"), "rb") as file:
                data = file.read()
        except OSError:
            self.send_text(500, "index.html is missing.", "text/plain; charset=utf-8")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path.split("?")[0] != "/api/chat":
            self.send_text(404, "Not found", "text/plain; charset=utf-8")
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(length) or b"{}")
            message = str(payload.get("message", "")).strip()
            reply = agent_v7.chat_reply(message) if message else "Please type a message."
        except Exception as error:
            reply = f"Server error: {error}"
        self.send_text(
            200, json.dumps({"reply": reply}, ensure_ascii=False), "application/json; charset=utf-8"
        )

    def log_message(self, format, *args):
        print("HTTP", format % args)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ChatHandler)
    print(f"Chatbot website: http://localhost:{PORT}/")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


if __name__ == "__main__":
    main()