"""A provider redelivery of a committed media message is the same admission, whatever staging name
its re-download got; changed bytes under the same provider id still conflict."""
from http.server import BaseHTTPRequestHandler


PNG = b'\x89PNG\r\n\x1a\n' + b'\x00' * 24


class _Media(BaseHTTPRequestHandler):
    body = PNG

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'image/png')
        self.send_header('Content-Length', str(len(self.body)))
        self.end_headers()
        self.wfile.write(self.body)

    def log_message(self, *args):
        pass


