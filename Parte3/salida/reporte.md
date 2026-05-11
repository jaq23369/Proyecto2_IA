# Resultados Parte 3

## Ranking promedio

| Ranking | Algoritmo | Rank promedio | Nodos promedio | Pasos promedio | Tiempo promedio (ms) | Veces en 1er lugar |
| ------- | --------- | ------------- | -------------- | -------------- | -------------------- | ------------------ |
| 1 | astar | 1.28 | 586.28 | 69.52 | 1.2662 | 18 |
| 2 | bfs | 2.56 | 1465.6 | 69.52 | 1.6383 | 0 |
| 3 | dfs | 2.6 | 1285.2 | 69.52 | 1.5973 | 7 |
| 4 | ucs | 3.56 | 1465.6 | 69.52 | 2.6221 | 0 |

## Resultados por escenario

| Escenario | Generador | Inicio | Fin | Dist. Manhattan | 1er | 2do | 3ro | 4to |
| --------- | --------- | ------ | --- | --------------- | --- | --- | --- | --- |
| 1 | prim | [42, 4] | [14, 10] | 34 | ASTAR | DFS | BFS | UCS |
| 2 | prim | [21, 30] | [1, 42] | 32 | DFS | ASTAR | BFS | UCS |
| 3 | prim | [33, 0] | [22, 28] | 39 | ASTAR | BFS | UCS | DFS |
| 4 | prim | [12, 34] | [34, 13] | 43 | ASTAR | DFS | BFS | UCS |
| 5 | prim | [36, 27] | [0, 36] | 45 | DFS | ASTAR | BFS | UCS |
| 6 | prim | [28, 47] | [16, 44] | 15 | ASTAR | DFS | BFS | UCS |
| 7 | prim | [40, 19] | [29, 29] | 21 | ASTAR | BFS | UCS | DFS |
| 8 | prim | [1, 20] | [43, 22] | 44 | ASTAR | DFS | BFS | UCS |
| 9 | prim | [6, 7] | [35, 41] | 63 | ASTAR | BFS | UCS | DFS |
| 10 | prim | [32, 21] | [26, 25] | 10 | ASTAR | BFS | UCS | DFS |
| 11 | prim | [17, 7] | [35, 46] | 57 | ASTAR | DFS | BFS | UCS |
| 12 | prim | [10, 48] | [38, 30] | 46 | ASTAR | BFS | UCS | DFS |
| 13 | prim | [8, 51] | [2, 21] | 36 | DFS | ASTAR | BFS | UCS |
| 14 | prim | [32, 10] | [8, 47] | 61 | DFS | ASTAR | BFS | UCS |
| 15 | prim | [23, 48] | [25, 26] | 24 | ASTAR | BFS | UCS | DFS |
| 16 | prim | [13, 33] | [29, 14] | 35 | ASTAR | BFS | UCS | DFS |
| 17 | prim | [43, 21] | [17, 11] | 36 | DFS | ASTAR | BFS | UCS |
| 18 | prim | [12, 54] | [37, 8] | 71 | ASTAR | DFS | BFS | UCS |
| 19 | prim | [2, 33] | [5, 13] | 23 | ASTAR | BFS | UCS | DFS |
| 20 | prim | [25, 42] | [2, 51] | 32 | DFS | ASTAR | BFS | UCS |
| 21 | prim | [27, 36] | [41, 21] | 29 | ASTAR | BFS | UCS | DFS |
| 22 | prim | [20, 2] | [36, 25] | 39 | ASTAR | BFS | UCS | DFS |
| 23 | prim | [32, 21] | [21, 41] | 31 | ASTAR | DFS | BFS | UCS |
| 24 | prim | [22, 7] | [30, 35] | 36 | ASTAR | BFS | UCS | DFS |
| 25 | prim | [24, 39] | [25, 50] | 12 | DFS | ASTAR | BFS | UCS |
