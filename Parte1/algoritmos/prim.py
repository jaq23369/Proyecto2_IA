from __future__ import annotations

import random

from .maze import Maze


def generate_prim(rows: int, cols: int, seed: int | None = None) -> dict:
    # La semilla permite repetir el mismo laberinto en futuras ejecuciones.
    rng = random.Random(seed)
    maze = Maze(rows, cols)

    # Prim empieza desde una celda aleatoria y va creciendo desde ahi.
    start = (rng.randrange(rows), rng.randrange(cols))
    visited = {start}

    # frontier guarda conexiones posibles entre el laberinto actual y celdas nuevas.
    frontier: list[tuple[tuple[int, int], tuple[int, int]]] = []
    steps: list[dict] = []

    def add_frontier(cell: tuple[int, int]) -> None:
        # Agrega vecinos no visitados como posibles siguientes conexiones.
        row, col = cell
        for _, neighbor in maze.neighbors(row, col):
            if neighbor not in visited:
                frontier.append((cell, neighbor))

    add_frontier(start)

    # El ciclo termina cuando todas las celdas ya forman parte del laberinto.
    while frontier and len(visited) < rows * cols:
        # Elegimos una frontera al azar para que el laberinto sea diferente cada vez.
        index = rng.randrange(len(frontier))
        current, neighbor = frontier.pop(index)

        # Si la celda vecina ya fue agregada, esta conexion formaria un ciclo.
        if neighbor in visited:
            continue

        # Conectamos la celda nueva quitando la pared entre ambas.
        direction = maze.remove_wall(current, neighbor)
        visited.add(neighbor)
        steps.append(
            {
                "cell": list(current),
                "neighbor": list(neighbor),
                "direction": direction,
            }
        )

        # La nueva celda ahora tambien puede expandir el laberinto.
        add_frontier(neighbor)

    # Devolvemos el laberinto final y los pasos que usara el visualizador.
    return maze.to_dict("prim", seed, steps)
