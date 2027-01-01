import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

os.chdir(sys.argv[1])


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        f = super().translate_path(path)
        return f + ".html" if os.path.isfile(f + ".html") else f

    def guess_type(self, path):
        return (
            "text/html"
            if "." not in os.path.basename(path)
            else super().guess_type(path)
        )

    def send_error(self, code, message=None, explain=None):
        if code == 404 and os.path.isfile("404.html"):
            self.send_response(code)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(open("404.html", "rb").read())
        else:
            super().send_error(code, message, explain)


ThreadingHTTPServer(("127.0.0.1", 8091), Handler).serve_forever()
