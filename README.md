# Proyecto 2 — Inteligencia Artificial

Segundo proyecto del curso de **Inteligencia Artificial**: comparación de algoritmos de búsqueda sobre laberintos generados aleatoriamente.

## Integrantes

| Nombre        | Carnet |
| ------------- | ------ |
| Diego Patzan  | 23525  |
| Luis Gonzalez | 23353  |
| Joel Jaquez   | 23369  |

## Enunciado

Las instrucciones completas del proyecto están en [`Instrucciones/Proyecto2.md`](Instrucciones/Proyecto2.md).

## Contenido del repositorio

| Carpeta        | Contenido |
| -------------- | --------- |
| [`Instrucciones/`](Instrucciones/) | Enunciado oficial del proyecto. |
| [`Parte1/`](Parte1/)               | **Problema 1:** generación de laberintos (Kruskal y Prim) y JSON en `salida/`. Detalle en [`Parte1/README.md`](Parte1/README.md). |
| [`Parte2/`](Parte2/)               | **Problema 2:** resolución del laberinto con algoritmos de búsqueda y visualización. Detalle en [`Parte2/README.md`](Parte2/README.md). |
| [`Parte3/`](Parte3/)               | **Problema 3:** comparación sistemática de algoritmos (25 escenarios, CSV/JSON y visualizador). Detalle en [`Parte3/README.md`](Parte3/README.md). |

## Requisitos

- **Python 3** (solo biblioteca estándar para las partes implementadas hasta ahora).

## Flujo rápido entre partes

1. En **`Parte1`** se generan los archivos JSON del laberinto en **`Parte1/salida/`**.
2. En **`Parte2`** se cargan esos JSON para resolver el laberinto y animar la búsqueda.
3. En **`Parte3`** se generan 25 escenarios `45 × 55`, se ejecutan BFS/DFS/UCS/A* y se exportan tablas comparativas en **`Parte3/salida/`**.
