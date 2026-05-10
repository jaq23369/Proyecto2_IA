from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Misma convencion que Parte1/algoritmos/maze.py para interpretar `walls`.
DELTAS: Dict[str, Tuple[int, int]] = {
    "top": (-1, 0),
    "right": (0, 1),
    "bottom": (1, 0),
    "left": (0, -1),
}

Cell = Tuple[int, int]
WallsGrid = List[List[Dict[str, bool]]]


def load_maze_from_json(path: Path | str) -> dict[str, Any]:
    # Carga el JSON del Problema 1 y valida campos minimos.
    file_path = Path(path)
    data = json.loads(file_path.read_text(encoding="utf-8"))
    required = {"rows", "cols", "walls", "start", "end"}
    missing = required - set(data.keys())
    if missing:
        raise ValueError(f"Faltan campos en el JSON: {sorted(missing)}")
    return data


def passable_neighbors(
    walls: WallsGrid,
    rows: int,
    cols: int,
    row: int,
    col: int,
) -> List[Cell]:
    # Vecinos alcanzables: la pared en esa direccion debe estar abierta (False).
    result: List[Cell] = []
    cell = walls[row][col]
    for direction, (dr, dc) in DELTAS.items():
        if not cell[direction]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                result.append((nr, nc))
    return result
