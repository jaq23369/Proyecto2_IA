# Parte 3 — Comparacion de algoritmos de busqueda (Problema 3)

Compara el desempeno de **BFS**, **DFS**, **UCS/Dijkstra** y **A\*** sobre varios
laberintos aleatorios de tamano **45 x 55**. Cada escenario usa un inicio y un fin
arbitrarios con distancia Manhattan minima de 10.

## Requisitos

Solo **Python estandar**. Esta parte reutiliza:

| Modulo | Uso |
| ------ | --- |
| `Parte1/algoritmos/kruskal.py` | Generacion de laberintos con Kruskal. |
| `Parte1/algoritmos/prim.py` | Generacion de laberintos con Prim. |
| `Parte2/algoritmos/search.py` | BFS, DFS, UCS y A*. |

## Ejecutar comparacion

Desde esta carpeta (`Parte3`):

```bash
python main.py
```

Por defecto genera **25 escenarios** con laberintos **45 x 55** usando **Prim**:

```bash
python main.py --rows 45 --cols 55 --mazes 25 --seed 2026 --generator prim
```

Tambien puede usarse Kruskal o ambos generadores:

```bash
python main.py --generator kruskal
python main.py --generator both
```

Cuando se usa `--generator both`, se generan 25 escenarios por cada generador.

## Salidas

| Ruta | Descripcion |
| ---- | ----------- |
| `salida/resultados.json` | Resultados completos: configuracion, resumen y cada escenario. |
| `salida/resumen.csv` | Una fila por algoritmo y escenario. |
| `salida/ranking_promedio.csv` | Ranking promedio final de los algoritmos. |
| `salida/reporte.md` | Tablas Markdown listas para usar como base del reporte. |
| `salida/escenarios/` | JSON de cada laberinto generado. |

## Criterio de ranking

En cada escenario se ordenan los algoritmos con estos criterios:

1. Que encuentren solucion.
2. Menor longitud de camino.
3. Menor cantidad de nodos explorados.
4. Menor tiempo de ejecucion.

Los laberintos generados por Kruskal y Prim son perfectos: son conexos y no tienen
ciclos. Por eso, normalmente existe un unico camino simple entre el inicio y el fin.
En esos casos, la longitud de camino suele coincidir entre algoritmos y la diferencia
principal aparece en nodos explorados y tiempo.

## Visualizador web

Primero genera resultados:

```bash
python main.py
```

Luego levanta el servidor:

```bash
python comparison_server.py
```

Abrir en el navegador:

```text
http://localhost:8002/visualizador/
```

El visualizador muestra el ranking promedio, una tabla por escenario y detalle de
metricas para BFS, DFS, UCS y A*.
