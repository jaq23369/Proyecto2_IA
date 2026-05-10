from __future__ import annotations

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from algoritmos.kruskal import generate_kruskal
from algoritmos.prim import generate_prim
from main import DEFAULT_COLS, DEFAULT_ROWS, DEFAULT_SEED, save_maze


ROOT_DIR = Path(__file__).resolve().parent


class MazeRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs) -> None:
        # El servidor sirve archivos desde la carpeta Problema1.
        # Asi el HTML puede cargar visualizador/ y salida/.
        super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed_url = urlparse(self.path)

        # Esta ruta es llamada por el boton Generar JSON del visualizador.
        if parsed_url.path == "/api/generate":
            self.handle_generate(parse_qs(parsed_url.query))
            return

        # Cualquier otra ruta se maneja como archivo normal: HTML, CSS, JS o JSON.
        super().do_GET()

    def handle_generate(self, query: dict[str, list[str]]) -> None:
        # Leemos filas, columnas y semilla desde la URL.
        # Si falta algun dato, usamos los valores por defecto.
        rows = read_int(query, "rows", DEFAULT_ROWS, minimum=5, maximum=100)
        cols = read_int(query, "cols", DEFAULT_COLS, minimum=5, maximum=120)
        seed = read_int(query, "seed", DEFAULT_SEED, minimum=1, maximum=999999)

        # Regeneramos los dos laberintos con el tamano elegido en la interfaz.
        kruskal = generate_kruskal(rows, cols, seed)
        prim = generate_prim(rows, cols, seed + 1)

        # Guardamos los JSON reales en Problema1/salida.
        kruskal_path = save_maze("laberinto_kruskal.json", kruskal)
        prim_path = save_maze("laberinto_prim.json", prim)

        # Respondemos al navegador con un resumen pequeno.
        payload = {
            "rows": rows,
            "cols": cols,
            "seed": seed,
            "files": {
                "kruskal": str(kruskal_path.relative_to(ROOT_DIR)),
                "prim": str(prim_path.relative_to(ROOT_DIR)),
            },
            "steps": {
                "kruskal": len(kruskal["steps"]),
                "prim": len(prim["steps"]),
            },
        }
        self.send_json(payload)

    def send_json(self, payload: dict) -> None:
        # Envia una respuesta JSON al navegador.
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def read_int(
    query: dict[str, list[str]],
    key: str,
    default: int,
    minimum: int,
    maximum: int,
) -> int:
    # Convierte un parametro de URL a entero y lo limita a un rango seguro.
    try:
        value = int(query.get(key, [default])[0])
    except (TypeError, ValueError):
        value = default

    return max(minimum, min(maximum, value))


def run() -> None:
    # Levanta el servidor local que permite visualizar y regenerar JSON.
    server = ThreadingHTTPServer(("localhost", 8000), MazeRequestHandler)
    print("Servidor del Problema 1 en http://localhost:8000/visualizador/")
    print("Presiona Ctrl+C para detenerlo.")
    server.serve_forever()


if __name__ == "__main__":
    run()
