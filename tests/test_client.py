import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from z2ip_sdk import Z2ipClient, Z2ipError

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("X-API-Key") != "test-key":
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b'{"message":"unauthorized"}')
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"items": []}).encode())

    def log_message(self, *args):
        pass

class ClientTest(unittest.TestCase):
    def test_request_and_error(self):
        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}"
            self.assertEqual(Z2ipClient("test-key", url).list_blocked_domains(), {"items": []})
            with self.assertRaises(Z2ipError) as error:
                Z2ipClient("wrong", url).list_ip_rules()
            self.assertEqual(error.exception.status, 401)
        finally:
            server.shutdown()
            server.server_close()
