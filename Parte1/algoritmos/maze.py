from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple


Direction = str
CellPosition = Tuple[int, int]

# Sirve para abrir la pared contraria en la celda vecina.
# Ejemplo: si salimos por la derecha, el vecino abre su pared izquierda.
OPPOSITE: Dict[Direction, Direction] = {
    "top": "bottom",
    "right": "left",
    "bottom": "top",
    "left": "right",
}

# Cambios de fila/columna para moverse en cada direccion.
DELTAS: Dict[Direction, CellPosition] = {
    "top": (-1, 0),
    "right": (0, 1),
    "bottom": (1, 0),
    "left": (0, -1),
}


@dataclass
class Maze:
    rows: int
    cols: int

    # walls guarda las cuatro paredes de cada celda.
    # True significa que la pared existe, False significa que ya fue abierta.
    walls: List[List[Dict[Direction, bool]]] = field(init=False)

    def __post_init__(self) -> None:
        if self.rows <= 0 or self.cols <= 0:
            raise ValueError("rows and cols must be positive")

        # El laberinto inicia completamente cerrado.
        self.walls = [
            [
                {"top": True, "right": True, "bottom": True, "left": True}
                for _ in range(self.cols)
            ]
            for _ in range(self.rows)
        ]

    def in_bounds(self, row: int, col: int) -> bool:
        # Verifica que una posicion exista dentro del grid.
        return 0 <= row < self.rows and 0 <= col < self.cols

    def remove_wall(self, a: CellPosition, b: CellPosition) -> Direction:
        # Quita la pared entre dos celdas vecinas.
        # Tambien quita la pared opuesta en la otra celda para mantener consistencia.
        row_a, col_a = a
        row_b, col_b = b
        delta = (row_b - row_a, col_b - col_a)

        # Convertimos la diferencia entre celdas en una direccion.
        direction = None
        for candidate, candidate_delta in DELTAS.items():
            if candidate_delta == delta:
                direction = candidate
                break

        if direction is None:
            raise ValueError(f"Cells {a} and {b} are not adjacent")

        # Abrimos la pared en ambas celdas.
        self.walls[row_a][col_a][direction] = False
        self.walls[row_b][col_b][OPPOSITE[direction]] = False
        return direction

    def neighbors(self, row: int, col: int) -> List[Tuple[Direction, CellPosition]]:
        # Devuelve los vecinos validos de una celda.
        # Los algoritmos usan esto para saber hacia donde pueden crecer.
        result: List[Tuple[Direction, CellPosition]] = []
        for direction, (dr, dc) in DELTAS.items():
            next_row = row + dr
            next_col = col + dc
            if self.in_bounds(next_row, next_col):
                result.append((direction, (next_row, next_col)))
        return result

    def to_dict(
        self,
        algorithm: str,
        seed: int | None,
        steps: List[dict],
    ) -> dict:
        # Este formato JSON lo usa el visualizador y tambien servira para el Problema 2.
        return {
            "algorithm": algorithm,
            "rows": self.rows,
            "cols": self.cols,
            "seed": seed,
            "start": [0, 0],
            "end": [self.rows - 1, self.cols - 1],
            "walls": self.walls,
            "steps": steps,
        }
