# Resultados Parte 3

## Ranking promedio

| Ranking | Algoritmo | Rank promedio | Nodos promedio | Pasos promedio | Tiempo promedio (ms) | Veces en 1er lugar |
| ------- | --------- | ------------- | -------------- | -------------- | -------------------- | ------------------ |
| 1 | astar | 1.16 | 429.8 | 60.24 | 1.0055 | 21 |
| 2 | dfs | 2.48 | 1068.04 | 60.24 | 1.6326 | 4 |
| 3 | bfs | 2.72 | 1222.16 | 60.24 | 1.5992 | 0 |
| 4 | ucs | 3.64 | 1222.16 | 60.24 | 2.6099 | 0 |

## Resultados por escenario

| Escenario | Generador | Inicio | Fin | Dist. Manhattan | 1er | 2do | 3ro | 4to |
| --------- | --------- | ------ | --- | --------------- | --- | --- | --- | --- |
| 1 | prim | [11, 4] | [9, 23] | 21 | DFS | ASTAR | BFS | UCS |
| 2 | prim | [14, 7] | [18, 24] | 21 | ASTAR | DFS | BFS | UCS |
| 3 | prim | [19, 27] | [2, 22] | 22 | ASTAR | BFS | UCS | DFS |
| 4 | prim | [37, 19] | [35, 36] | 19 | ASTAR | DFS | BFS | UCS |
| 5 | prim | [43, 39] | [41, 47] | 10 | ASTAR | BFS | UCS | DFS |
| 6 | prim | [19, 29] | [39, 11] | 38 | ASTAR | DFS | BFS | UCS |
| 7 | prim | [39, 29] | [22, 4] | 42 | ASTAR | DFS | BFS | UCS |
| 8 | prim | [12, 52] | [6, 2] | 56 | ASTAR | DFS | BFS | UCS |
| 9 | prim | [36, 45] | [43, 32] | 20 | ASTAR | DFS | BFS | UCS |
| 10 | prim | [30, 50] | [27, 17] | 36 | ASTAR | BFS | UCS | DFS |
| 11 | prim | [36, 46] | [33, 38] | 11 | ASTAR | BFS | UCS | DFS |
| 12 | prim | [16, 3] | [26, 51] | 58 | ASTAR | DFS | BFS | UCS |
| 13 | prim | [32, 15] | [24, 45] | 38 | ASTAR | DFS | BFS | UCS |
| 14 | prim | [37, 2] | [15, 15] | 35 | DFS | ASTAR | BFS | UCS |
| 15 | prim | [16, 21] | [32, 52] | 47 | DFS | ASTAR | BFS | UCS |
| 16 | prim | [43, 25] | [9, 9] | 50 | ASTAR | BFS | UCS | DFS |
| 17 | prim | [39, 23] | [30, 47] | 33 | ASTAR | BFS | UCS | DFS |
| 18 | prim | [43, 40] | [36, 36] | 11 | ASTAR | BFS | UCS | DFS |
| 19 | prim | [20, 25] | [30, 43] | 28 | ASTAR | DFS | BFS | UCS |
| 20 | prim | [41, 10] | [39, 20] | 12 | ASTAR | DFS | UCS | BFS |
| 21 | prim | [29, 42] | [41, 51] | 21 | ASTAR | DFS | BFS | UCS |
| 22 | prim | [33, 14] | [4, 26] | 41 | ASTAR | BFS | UCS | DFS |
| 23 | prim | [40, 22] | [13, 50] | 55 | ASTAR | DFS | BFS | UCS |
| 24 | prim | [5, 40] | [10, 54] | 19 | DFS | ASTAR | BFS | UCS |
| 25 | prim | [36, 31] | [8, 43] | 40 | ASTAR | DFS | BFS | UCS |
