from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[2]

class AssetHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

class AssetServer:
    def __init__(self):
        directory = ROOT / "frontend" / "public" / "nemu-original"

        handler = partial(
            AssetHandler,
            directory=str(directory)
        )

        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            handler
        )

        self.thread = Thread(
            target=self.server.serve_forever,
            daemon=True
        )

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server.server_port}"

    def start(self):
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
