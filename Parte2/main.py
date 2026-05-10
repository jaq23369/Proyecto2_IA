from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from algoritmos.maze_loader import load_maze_from_json
from algoritmos.search import solve


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Resuelve un laberinto exportado del Problema 1 (JSON con walls)."
    )
    parser.add_argument(
        "--maze",
        type=Path,
        required=True,
        help="Ruta al archivo JSON (por ejemplo ../Parte1/salida/laberinto_prim.json).",
    )
    parser.add_argument(
        "--algorithm",
        default="bfs",
        choices=["bfs", "dfs", "ucs", "astar"],
        help="Algoritmo de busqueda.",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Si se define, guarda el resultado completo en este archivo JSON.",
    )
    args = parser.parse_args()

    data = load_maze_from_json(args.maze)
    walls = data["walls"]
    rows = int(data["rows"])
    cols = int(data["cols"])
    start = (int(data["start"][0]), int(data["start"][1]))
    end = (int(data["end"][0]), int(data["end"][1]))

    t0 = time.perf_counter()
    result = solve(walls, rows, cols, start, end, args.algorithm)
    elapsed_ms = (time.perf_counter() - t0) * 1000

    payload = {
        "algorithm": result.algorithm,
        "maze_file": str(args.maze),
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

    print(f"Archivo: {args.maze}")
    print(f"Algoritmo: {result.algorithm}")
    print(f"Dimensiones: {rows} x {cols}")
    print(f"Entrada (JSON 0-based): {start}  Salida: {end}")
    print(f"Entrada (1-based enunciado): ({start[0] + 1}, {start[1] + 1})  Salida: ({end[0] + 1}, {end[1] + 1})")
    print(f"Nodos explorados: {result.nodes_explored}")
    print(f"Celdas en el camino: {result.path_cells}")
    print(f"Pasos del camino: {result.path_steps}")
    print(f"Tiempo: {elapsed_ms:.4f} ms")

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"Resultado guardado en: {args.json_out}")


if __name__ == "__main__":
    main()
