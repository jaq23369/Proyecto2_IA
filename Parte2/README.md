# Parte 2 — Solución del laberinto (Problema 2)

Resuelve un laberinto cargado desde el JSON generado en **Parte 1**: encuentra un camino entre la celda inicial y la final definidas en el archivo, muestra **celdas exploradas** y **camino**, y expone **estadísticas** (longitud del camino en pasos, nodos explorados, tiempo de cómputo en el servidor).

Algoritmos disponibles:

- **BFS** — camino mínimo en número de pasos (grafo no ponderado).
- **DFS** — búsqueda en profundidad (el camino puede coincidir con el único camino simple en un laberinto perfecto).
- **UCS** — costo uniforme (costo 1 por paso; equivalente al óptimo en este modelo).
- **A\*** — heurística **Manhattan** hasta la meta.

## Requisitos

Solo **Python estándar**. Los laberintos deben existir en **`Parte1/salida/`** (por ejemplo tras ejecutar `Parte1/main.py` o el visualizador de Parte 1).

## Archivos principales

| Ruta | Descripción |
| ---- | ----------- |
| `algoritmos/maze_loader.py` | Lee el JSON y calcula vecinos según paredes abiertas. |
| `algoritmos/search.py` | Implementación de BFS, DFS, UCS y A\*. |
| `main.py` | CLI: resuelve un archivo `--maze` e imprime estadísticas; opción `--json-out`. |
| `solver_server.py` | Servidor HTTP: sirve el visualizador, expone `/api/solve` y sirve los JSON de `Parte1/salida/` bajo `/Parte1/salida/`. |
| `visualizador/` | Interfaz web para cargar Prim/Kruskal, resolver y animar exploración + camino. |

## Uso por terminal

Desde esta carpeta (`Parte2`):

```bash
cd /ruta/al/Proyecto2_IA/Parte2
```

Ejemplo con el laberinto Prim:

```bash
python main.py --maze ../Parte1/salida/laberinto_prim.json --algorithm bfs
```

Opciones de algoritmo: `bfs`, `dfs`, `ucs`, `astar`.

Guardar resultado completo en JSON:

```bash
python main.py --maze ../Parte1/salida/laberinto_kruskal.json --algorithm astar --json-out salida/ejemplo_astar.json
```

## Visualizador web

```bash
cd /ruta/al/Proyecto2_IA/Parte2
python solver_server.py
```

Abrir: **http://localhost:8001/visualizador/**

1. **Cargar JSON** — elige Prim o Kruskal (lee `Parte1/salida/` vía el servidor).
2. Elige algoritmo y **Resolver** — anima exploración y camino; muestra nodos explorados, pasos del camino y tiempo.

**Puerto:** `8001` (el generador de Parte 1 usa **8000**; pueden ejecutarse a la vez).

Detener: **Ctrl+C**.

## API del servidor

- `GET /api/solve?source=prim|kruskal&algorithm=bfs|dfs|ucs|astar`  
  Devuelve JSON con `explored`, `path`, `stats` (`nodes_explored`, `path_steps`, `time_ms`, etc.).

## Coordenadas y enunciado

El JSON usa coordenadas **0-based**. El enunciado suele expresar la entrada y salida como **(1, 1)** y **(M, N)** en 1-based; eso corresponde a **(0, 0)** y **(rows − 1, cols − 1)** en el archivo.
