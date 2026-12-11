
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime
import json

HOST = "0.0.0.0"
PORT = 8765

WATCHER_DIR = Path(r"C:\Users\Super\Desktop\OKX_WATCHER")

MARKET_FILE = WATCHER_DIR / "market_summary.json"
REPORT_FILE = WATCHER_DIR / "ai_market_report.txt"


class APIHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        body = json.dumps(
            data, ensure_ascii=False
        ).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/health":
            self.send_json({
                "status": "online",
                "service": "AI CRYPTO ANALYST",
                "time": datetime.now().isoformat(),
                "message": "API server is working"
            })

        elif path == "/market":
            try:
                if not MARKET_FILE.exists():
                    self.send_json({
                        "error": "Market data file not found"
                    }, 404)
                    return

                with open(MARKET_FILE, "r", encoding="utf-8") as file:
                    market_data = json.load(file)

                self.send_json(market_data)

            except Exception as error:
                self.send_json({
                    "error": str(error)
                }, 500)

        elif path == "/report":
            try:
                if not REPORT_FILE.exists():
                    self.send_json({
                        "error": "AI report file not found"
                    }, 404)
                    return

                report = REPORT_FILE.read_text(encoding="utf-8")

                self.send_json({
                    "status": "success",
                    "report": report
                })

            except Exception as error:
                self.send_json({
                    "error": str(error)
                }, 500)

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
    print("Market: http://192.168.31.36:8765/market")
    print("Report: http://192.168.31.36:8765/report")
    print("Status: ONLINE")
    print("=" * 45)

    server.serve_forever()
