from __future__ import annotations

import random
from dataclasses import dataclass

from .maze import Maze


@dataclass
class UnionFind:
    # parent indica a que grupo pertenece cada celda.
    # Al inicio cada celda es su propio grupo.
    parent: dict[tuple[int, int], tuple[int, int]]

    # rank ayuda a unir grupos sin que la estructura crezca innecesariamente.
    rank: dict[tuple[int, int], int]

    @classmethod
    def from_grid(cls, rows: int, cols: int) -> "UnionFind":
        # Creamos una entrada para cada celda del laberinto.
        cells = [(row, col) for row in range(rows) for col in range(cols)]
        return cls(
            parent={cell: cell for cell in cells},
            rank={cell: 0 for cell in cells},
        )

    def find(self, cell: tuple[int, int]) -> tuple[int, int]:
        # Busca el representante del grupo de una celda.
        # Si la celda apunta a otro padre, comprimimos el camino para acelerar.
        if self.parent[cell] != cell:
            self.parent[cell] = self.find(self.parent[cell])
        return self.parent[cell]

    def union(self, a: tuple[int, int], b: tuple[int, int]) -> bool:
        # Intentamos unir los grupos de dos celdas.
        # Si ya tienen el mismo representante, unirlas formaria un ciclo.
        root_a = self.find(a)
        root_b = self.find(b)

        if root_a == root_b:
            return False

        if self.rank[root_a] < self.rank[root_b]:
            self.parent[root_a] = root_b
        elif self.rank[root_a] > self.rank[root_b]:
            self.parent[root_b] = root_a
        else:
            self.parent[root_b] = root_a
            self.rank[root_a] += 1

        return True


def generate_kruskal(rows: int, cols: int, seed: int | None = None) -> dict:
    # La semilla permite repetir exactamente el mismo laberinto si se necesita.
    rng = random.Random(seed)
    maze = Maze(rows, cols)
    union_find = UnionFind.from_grid(rows, cols)
    walls: list[tuple[tuple[int, int], tuple[int, int]]] = []

    # Cada pared candidata representa una posible conexion entre celdas vecinas.
    # Solo agregamos derecha y abajo para no repetir la misma pared dos veces.
    for row in range(rows):
        for col in range(cols):
            if col + 1 < cols:
                walls.append(((row, col), (row, col + 1)))
            if row + 1 < rows:
                walls.append(((row, col), (row + 1, col)))

    # Kruskal revisa las paredes en orden aleatorio para producir laberintos distintos.
    rng.shuffle(walls)
    steps: list[dict] = []

    for current, neighbor in walls:
        # Solo quitamos la pared si conecta dos grupos diferentes.
        # Asi el laberinto queda conectado, pero sin ciclos.
        if union_find.union(current, neighbor):
            direction = maze.remove_wall(current, neighbor)
            steps.append(
                {
                    "cell": list(current),
                    "neighbor": list(neighbor),
                    "direction": direction,
                }
            )

    # El diccionario incluye el laberinto final y los pasos para animarlo en HTML.
    return maze.to_dict("kruskal", seed, steps)
