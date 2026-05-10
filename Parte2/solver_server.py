from __future__ import annotations

import json
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from algoritmos.maze_loader import load_maze_from_json
from algoritmos.search import solve


ROOT_DIR = Path(__file__).resolve().parent
MAZE_DIR = ROOT_DIR.parent / "Parte1" / "salida"

MAZE_FILES = {
    "prim": MAZE_DIR / "laberinto_prim.json",
    "kruskal": MAZE_DIR / "laberinto_kruskal.json",
}

# Nombres permitidos para GET /Parte1/salida/<archivo> (el JSON vive fuera de Parte2/).
PUBLIC_MAZE_JSON = frozenset({"laberinto_prim.json", "laberinto_kruskal.json"})


class SolverRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed_url = urlparse(self.path)

        if parsed_url.path == "/api/solve":
            self.handle_solve(parse_qs(parsed_url.query))
            return

        if self.try_serve_parte1_maze(parsed_url.path):
            return

        super().do_GET()

    def try_serve_parte1_maze(self, path: str) -> bool:
        # El visualizador pide /Parte1/salida/*.json; esos archivos estan en el repo,
        # no dentro de la carpeta Parte2 que usa SimpleHTTPRequestHandler como raiz.
        prefix = "/Parte1/salida/"
        if not path.startswith(prefix):
            return False

        name = path[len(prefix) :].split("/", maxsplit=1)[0]
        if name not in PUBLIC_MAZE_JSON:
            self.send_error(404, "Archivo no permitido")
            return True

        file_path = (MAZE_DIR / name).resolve()
        try:
            file_path.relative_to(MAZE_DIR.resolve())
        except ValueError:
            self.send_error(404, "Ruta invalida")
            return True

        if not file_path.is_file():
            self.send_error(
                404,
                "Genera primero los JSON con Parte1/main.py o el visualizador del Problema 1.",
            )
            return True

        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        return True

    def handle_solve(self, query: dict[str, list[str]]) -> None:
        source = (query.get("source") or ["prim"])[0].lower()
        algorithm = (query.get("algorithm") or ["bfs"])[0].lower()

        maze_path = MAZE_FILES.get(source)
        if maze_path is None or not maze_path.is_file():
            self.send_error_payload(
                404,
                f"No se encontro el laberinto para source={source}. Esperado en {maze_path}",
            )
            return

        try:
            if algorithm not in ("bfs", "dfs", "ucs", "astar"):
                raise ValueError(f"Algoritmo invalido: {algorithm}")

            data = load_maze_from_json(maze_path)
            walls = data["walls"]
            rows = int(data["rows"])
            cols = int(data["cols"])
            start = (int(data["start"][0]), int(data["start"][1]))
            end = (int(data["end"][0]), int(data["end"][1]))

            t0 = time.perf_counter()
            result = solve(walls, rows, cols, start, end, algorithm)
            elapsed_ms = (time.perf_counter() - t0) * 1000

            payload = {
                "ok": True,
                "maze_file": str(maze_path.relative_to(ROOT_DIR.parent)),
                "maze_algorithm": data.get("algorithm"),
                "search_algorithm": result.algorithm,
                "rows": rows,
                "cols": cols,
                "start": list(start),
                "end": list(end),
                "explored": [list(cell) for cell in result.explored],
                "path": [list(cell) for cell in result.path],
                "stats": {
                    "nodes_explored": result.nodes_explored,
                    "path_cells": result.path_cells,
                    "path_steps": result.path_steps,
                    "time_ms": round(elapsed_ms, 4),
                },
            }
            self.send_json(payload)
        except ValueError as error:
            self.send_error_payload(400, str(error))

    def send_json(self, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_error_payload(self, status: int, message: str) -> None:
        body = json.dumps({"ok": False, "error": message}).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run() -> None:
    server = ThreadingHTTPServer(("localhost", 8001), SolverRequestHandler)
    print("Servidor del Problema 2 en http://localhost:8001/visualizador/")
    print("Presiona Ctrl+C para detenerlo.")
    server.serve_forever()


if __name__ == "__main__":
    run()
