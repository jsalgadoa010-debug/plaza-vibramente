# Servidor local mínimo: sirve la página de render y guarda los cuadros que llegan por POST.
import http.server, os, sys

ROOT, PORT = sys.argv[1], int(sys.argv[2])
os.makedirs(os.path.join(ROOT, "frames"), exist_ok=True)

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a):
        pass
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.path.startswith("/frame/"):
            i = int(self.path.rsplit("/", 1)[1])
            open(os.path.join(ROOT, "frames", f"{i:05d}.jpg"), "wb").write(body)
        elif self.path == "/done":
            open(os.path.join(ROOT, "DONE"), "w").write("1")
        else:
            open(os.path.join(ROOT, "log.txt"), "ab").write(body + b"\n")
        self.send_response(200)
        self.end_headers()

http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
