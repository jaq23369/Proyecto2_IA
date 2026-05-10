from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass
from typing import Dict, Iterable, List, Literal, Optional, Set, Tuple

from algoritmos.maze_loader import Cell, WallsGrid, passable_neighbors

AlgorithmName = Literal["bfs", "dfs", "ucs", "astar"]


@dataclass
class SolveResult:
    algorithm: str
    start: Cell
    end: Cell
    explored: List[Cell]
    path: List[Cell]
    nodes_explored: int
    path_cells: int
    path_steps: int


def _reconstruct_path(parent: Dict[Cell, Optional[Cell]], end: Cell, start: Cell) -> List[Cell]:
    if end not in parent:
        return []
    cells: List[Cell] = []
    current: Optional[Cell] = end
    while current is not None:
        cells.append(current)
        current = parent[current]
    cells.reverse()
    if not cells or cells[0] != start:
        return []
    return cells


def _manhattan(a: Cell, b: Cell) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def solve_bfs(
    walls: WallsGrid,
    rows: int,
    cols: int,
    start: Cell,
    end: Cell,
) -> Tuple[List[Cell], Dict[Cell, Optional[Cell]]]:
    queue: deque[Cell] = deque([start])
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    explored: List[Cell] = []

    while queue:
        current = queue.popleft()
        explored.append(current)
        if current == end:
            break
        for nxt in passable_neighbors(walls, rows, cols, current[0], current[1]):
            if nxt not in parent:
                parent[nxt] = current
                queue.append(nxt)

    return explored, parent


def solve_dfs(
    walls: WallsGrid,
    rows: int,
    cols: int,
    start: Cell,
    end: Cell,
) -> Tuple[List[Cell], Dict[Cell, Optional[Cell]]]:
    stack: List[Cell] = [start]
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    explored: List[Cell] = []
    visited: Set[Cell] = set()

    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        explored.append(current)
        if current == end:
            break
        neighbors = passable_neighbors(walls, rows, cols, current[0], current[1])
        for nxt in reversed(neighbors):
            if nxt not in parent:
                parent[nxt] = current
                stack.append(nxt)

    return explored, parent


def solve_ucs(
    walls: WallsGrid,
    rows: int,
    cols: int,
    start: Cell,
    end: Cell,
) -> Tuple[List[Cell], Dict[Cell, Optional[Cell]]]:
    counter = 0
    heap: List[Tuple[int, int, Cell]] = [(0, counter, start)]
    best_cost: Dict[Cell, int] = {start: 0}
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    explored: List[Cell] = []
    visited: Set[Cell] = set()

    while heap:
        cost, _, current = heapq.heappop(heap)
        if current in visited:
            continue
        if cost != best_cost.get(current, -1):
            continue
        visited.add(current)
        explored.append(current)
        if current == end:
            break
        for nxt in passable_neighbors(walls, rows, cols, current[0], current[1]):
            next_cost = cost + 1
            if next_cost < best_cost.get(nxt, 10**18):
                best_cost[nxt] = next_cost
                parent[nxt] = current
                counter += 1
                heapq.heappush(heap, (next_cost, counter, nxt))

    return explored, parent


def solve_astar(
    walls: WallsGrid,
    rows: int,
    cols: int,
    start: Cell,
    end: Cell,
) -> Tuple[List[Cell], Dict[Cell, Optional[Cell]]]:
    counter = 0
    open_heap: List[Tuple[int, int, int, Cell]] = []
    heapq.heappush(open_heap, (_manhattan(start, end), 0, counter, start))

    g_score: Dict[Cell, int] = {start: 0}
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    explored: List[Cell] = []
    closed: Set[Cell] = set()

    while open_heap:
        f_score, g_current, _, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        if g_current != g_score.get(current, -1):
            continue
        closed.add(current)
        explored.append(current)
        if current == end:
            break

        for nxt in passable_neighbors(walls, rows, cols, current[0], current[1]):
            tentative_g = g_current + 1
            if tentative_g < g_score.get(nxt, 10**18):
                g_score[nxt] = tentative_g
                parent[nxt] = current
                counter += 1
                f = tentative_g + _manhattan(nxt, end)
                heapq.heappush(open_heap, (f, tentative_g, counter, nxt))

    return explored, parent


_SOLVERS = {
    "bfs": solve_bfs,
    "dfs": solve_dfs,
    "ucs": solve_ucs,
    "astar": solve_astar,
}


def solve(
    walls: WallsGrid,
    rows: int,
    cols: int,
    start: Cell,
    end: Cell,
    algorithm: AlgorithmName = "bfs",
) -> SolveResult:
    start_cell = (int(start[0]), int(start[1]))
    end_cell = (int(end[0]), int(end[1]))

    key = algorithm.lower()
    if key not in _SOLVERS:
        raise ValueError(f"Algoritmo no soportado: {algorithm}")

    explored, parent = _SOLVERS[key](walls, rows, cols, start_cell, end_cell)
    path = _reconstruct_path(parent, end_cell, start_cell)
    path_cells = len(path)
    path_steps = max(0, path_cells - 1)

    return SolveResult(
        algorithm=key,
        start=start_cell,
        end=end_cell,
        explored=explored,
        path=path,
        nodes_explored=len(explored),
        path_cells=path_cells,
        path_steps=path_steps,
    )


def list_algorithms() -> Iterable[str]:
    return _SOLVERS.keys()
