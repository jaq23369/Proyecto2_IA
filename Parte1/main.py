from __future__ import annotations

import argparse
import json
from pathlib import Path

from algoritmos.kruskal import generate_kruskal
from algoritmos.prim import generate_prim


DEFAULT_ROWS = 20
DEFAULT_COLS = 30
DEFAULT_SEED = 2026

# Todos los JSON generados se guardan en Problema1/salida.
OUTPUT_DIR = Path(__file__).resolve().parent / "salida"


def save_maze(filename: str, data: dict) -> Path:
    # Crea la carpeta de salida si aun no existe.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / filename

    # indent=2 deja el JSON legible para revisarlo a mano.
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


def main() -> None:
    # Estos argumentos permiten cambiar el tamano sin editar el codigo.
    parser = argparse.ArgumentParser(
        description="Genera laberintos con Kruskal y Prim para el Problema 1."
    )
    parser.add_argument("--rows", type=int, default=DEFAULT_ROWS)
    parser.add_argument("--cols", type=int, default=DEFAULT_COLS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()

    # Generamos ambos laberintos con el mismo tamano.
    # Prim usa seed + 1 para que no produzca una secuencia aleatoria igual a Kruskal.
    kruskal = generate_kruskal(args.rows, args.cols, args.seed)
    prim = generate_prim(args.rows, args.cols, args.seed + 1)

    # Estos archivos son los que despues puede reutilizar el Problema 2.
    kruskal_path = save_maze("laberinto_kruskal.json", kruskal)
    prim_path = save_maze("laberinto_prim.json", prim)

    print(f"Kruskal guardado en: {kruskal_path}")
    print(f"Prim guardado en: {prim_path}")
    print(f"Dimensiones: {args.rows} x {args.cols}")


if __name__ == "__main__":
    main()
