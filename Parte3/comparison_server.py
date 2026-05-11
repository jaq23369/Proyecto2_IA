from __future__ import annotations

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


ROOT_DIR = Path(__file__).resolve().parent
RESULTS_PATH = ROOT_DIR / "salida" / "resultados.json"


class ComparisonRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed_url = urlparse(self.path)
        if parsed_url.path == "/api/results":
            self.handle_results()
            return
        super().do_GET()

    def handle_results(self) -> None:
        if not RESULTS_PATH.is_file():
            self.send_json(
                {
                    "ok": False,
                    "error": "No existe Parte3/salida/resultados.json. Ejecuta primero python main.py.",
                },
                status=404,
            )
            return

        payload = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
        payload["ok"] = True
        self.send_json(payload)

    def send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run() -> None:
    server = ThreadingHTTPServer(("localhost", 8002), ComparisonRequestHandler)
    print("Servidor del Problema 3 en http://localhost:8002/visualizador/")
    print("Presiona Ctrl+C para detenerlo.")
    server.serve_forever()


if __name__ == "__main__":
    run()
