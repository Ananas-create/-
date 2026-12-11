from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from datetime import datetime

HOST = "0.0.0.0"
PORT = 8765


class APIHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        body = json.dumps(
            data, ensure_ascii=False
        ).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] == "/health":
            self.send_json({
                "status": "online",
                "service": "AI CRYPTO ANALYST",
                "time": datetime.now().isoformat(),
                "message": "API server is working"
            })
        else:
            self.send_json({
                "error": "Endpoint not found"
            }, 404)

    def log_message(self, format, *args):
        print("[API]", format % args)


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), APIHandler)

    print("=" * 45)
    print("       AI CRYPTO ANALYST API")
    print("=" * 45)
    print("Server: http://192.168.31.36:8765")
    print("Health: http://192.168.31.36:8765/health")
    print("Status: ONLINE")
    print("=" * 45)

    server.serve_forever()