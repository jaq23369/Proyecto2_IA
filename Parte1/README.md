# Parte 1 — Generación de laberintos (Problema 1)

Generación aleatoria de laberintos en una rejilla **M × N** usando dos algoritmos de árbol de expansión mínima:

- **Kruskal**
- **Prim**

Cada uno produce un laberinto **perfecto** (conexo y sin ciclos). Los resultados se guardan en JSON para reutilizarlos en **Parte 2**.

## Requisitos

Solo **Python estándar** (sin dependencias externas).

## Archivos principales

| Ruta | Descripción |
| ---- | ----------- |
| `algoritmos/maze.py` | Estructura del laberinto: paredes `top`, `right`, `bottom`, `left`; vecinos y apertura de paredes. |
| `algoritmos/kruskal.py` | Kruskal con `UnionFind`; evita ciclos al unir componentes. |
| `algoritmos/prim.py` | Prim desde una celda aleatoria y expansión por frontera. |
| `main.py` | CLI: genera ambos JSON en `salida/`. |
| `generator_server.py` | Servidor HTTP local para el visualizador y regeneración de JSON desde el navegador. |
| `visualizador/` | Interfaz web (HTML, CSS, JS) para cargar JSON y animar la construcción. |
| `salida/laberinto_kruskal.json` | Laberinto Kruskal (se sobrescribe al regenerar). |
| `salida/laberinto_prim.json` | Laberinto Prim (se sobrescribe al regenerar). |

## Generar JSON desde terminal

Desde esta carpeta (`Parte1`):

```bash
cd /ruta/al/Proyecto2_IA/Parte1
```

Por defecto **20 × 30**:

```bash
python main.py
```

Por ejemplo **60 × 80** (como en el enunciado del problema 2):

```bash
python main.py --rows 60 --cols 80 --seed 2026
```

Salida:

```text
salida/laberinto_kruskal.json
salida/laberinto_prim.json
```

## Visualizador web

```bash
cd /ruta/al/Proyecto2_IA/Parte1
python generator_server.py
```

Abrir en el navegador: **http://localhost:8000/visualizador/**

- Elegir Kruskal o Prim.
- Cargar JSON existente o cambiar filas/columnas y usar **Generar JSON** para escribir de nuevo `salida/`.
- **Animar** la construcción paso a paso.

Detener el servidor: **Ctrl+C**.

## Formato del JSON

| Campo | Descripción |
| ----- | ----------- |
| `algorithm` | Identificador del generador (`kruskal` / `prim`). |
| `rows`, `cols` | Dimensiones de la rejilla. |
| `seed` | Semilla usada. |
| `start`, `end` | Celdas sugeridas (coordenadas **0-based** en el JSON). |
| `walls` | Estado final de paredes por celda. |
| `steps` | Pasos para animar la construcción (hay **rows × cols − 1** pasos). |

## Comprobar la generación

Para un laberinto de **N** celdas, el número de pasos debe ser **N − 1**.

Ejemplo rápido (ajusta la ruta si ejecutas desde la raíz del repo):

```bash
python -c "import json; d=json.load(open('salida/laberinto_prim.json')); print(d['algorithm'], d['rows'], d['cols'], len(d['steps']), 'esperado:', d['rows']*d['cols']-1)"
```

Para **20 × 30**: `599` pasos esperados. Para **60 × 80**: `4799` pasos esperados.
