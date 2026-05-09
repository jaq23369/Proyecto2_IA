# Proyecto 2 - Inteligencia Artificial

Segundo proyecto del curso de Inteligencia Artificial. El objetivo general es trabajar con algoritmos de busqueda y generacion de laberintos.

---

## Integrantes

| Nombre | Carnet |
| --- | --- |
| Diego Patzan | 23525 |
| Luis Gonzalez | 23353 |
| Joel Jaquez | 23369 |

---

## Estructura del repositorio

```text
Proyecto2_IA/
  Instrucciones/
    Proyecto2.md
  Informe/
  Problema1/
    algoritmos/
      __init__.py
      maze.py
      kruskal.py
      prim.py
    salida/
      laberinto_kruskal.json
      laberinto_prim.json
    visualizador/
      index.html
      styles.css
      app.js
    generator_server.py
    main.py
    README.md
  Problema2/
  Problema3/
  .gitignore
  README.md
```

---

## Problema 1

El Problema 1 genera laberintos aleatorios usando dos algoritmos de arbol de expansion:

- Kruskal
- Prim

Cada algoritmo genera un laberinto perfecto, es decir, un laberinto conectado y sin ciclos. El resultado se guarda en archivos JSON para que despues puedan ser reutilizados por el Problema 2.

### Archivos principales

#### Algoritmos

- **`Problema1/algoritmos/maze.py`**:
  Define la estructura comun del laberinto. Cada celda tiene cuatro paredes: `top`, `right`, `bottom` y `left`. Este archivo tambien contiene funciones para validar posiciones, obtener vecinos y remover paredes entre celdas.

- **`Problema1/algoritmos/kruskal.py`**:
  Implementa el algoritmo de Kruskal. Usa una estructura `UnionFind` para saber si dos celdas ya estan conectadas. Si no estan conectadas, se quita la pared entre ellas; si ya estan conectadas, no se quita para evitar ciclos.

- **`Problema1/algoritmos/prim.py`**:
  Implementa el algoritmo de Prim. Empieza desde una celda aleatoria y expande el laberinto usando una lista de fronteras. En cada paso conecta una celda nueva al laberinto.

#### Entrada y salida

- **`Problema1/main.py`**:
  Ejecuta Kruskal y Prim desde terminal. Genera los archivos JSON dentro de `Problema1/salida/`.

- **`Problema1/salida/laberinto_kruskal.json`**:
  Laberinto generado con Kruskal.

- **`Problema1/salida/laberinto_prim.json`**:
  Laberinto generado con Prim.

#### Visualizador web

- **`Problema1/generator_server.py`**:
  Levanta un servidor local para usar el visualizador web. Tambien permite regenerar los JSON desde el navegador cuando se cambian las filas o columnas.

- **`Problema1/visualizador/index.html`**:
  Interfaz principal del visualizador.

- **`Problema1/visualizador/styles.css`**:
  Estilos visuales del sitio.

- **`Problema1/visualizador/app.js`**:
  Logica del visualizador. Carga los JSON, anima los pasos de construccion y permite pedir al servidor que regenere los laberintos.

### Formato de los JSON

Cada JSON contiene:

| Campo | Descripcion |
| --- | --- |
| `algorithm` | Nombre del algoritmo usado. |
| `rows` | Cantidad de filas. |
| `cols` | Cantidad de columnas. |
| `seed` | Semilla usada para generar el laberinto. |
| `start` | Celda inicial sugerida. |
| `end` | Celda final sugerida. |
| `walls` | Paredes finales del laberinto. |
| `steps` | Pasos usados para construir el laberinto y animarlo. |

---

## Instrucciones de ejecucion para el Problema 1

### Requisitos previos

No se necesitan librerias externas para el Problema 1. Se usa solamente Python estandar.

### Preparar el entorno

Desde la raiz del proyecto:

```bash
cd /ruta/del/proyecto/Proyecto2_IA
```

Crear el entorno virtual:

```bash
python3 -m venv Problema1/env
```

Activar el entorno virtual:

```bash
source Problema1/env/bin/activate
```

### Generar JSON desde terminal

Para generar los laberintos con el tamano por defecto `20 x 30`:

```bash
python Problema1/main.py
```

Para generar laberintos con otro tamano, por ejemplo `60 x 80`:

```bash
python Problema1/main.py --rows 60 --cols 80 --seed 2026
```

Esto crea o actualiza:

```text
Problema1/salida/laberinto_kruskal.json
Problema1/salida/laberinto_prim.json
```

### Levantar el visualizador web

La forma recomendada es usar el servidor propio del Problema 1:

```bash
cd Problema1
python generator_server.py
```

Luego abrir en el navegador:

```text
http://localhost:8000/visualizador/
```

Desde el visualizador se puede:

- Seleccionar Kruskal o Prim.
- Cargar el JSON existente.
- Animar la construccion del laberinto.
- Cambiar filas y columnas.
- Presionar `Generar JSON` para actualizar los archivos en `salida/`.

Para detener el servidor:

```bash
Ctrl + C
```

### Verificar que el JSON se genero bien

Para Kruskal:

```bash
python -c "import json; d=json.load(open('Problema1/salida/laberinto_kruskal.json')); print(d['algorithm'], d['rows'], d['cols'], len(d['steps']), 'esperado:', d['rows']*d['cols']-1)"
```

Para Prim:

```bash
python -c "import json; d=json.load(open('Problema1/salida/laberinto_prim.json')); print(d['algorithm'], d['rows'], d['cols'], len(d['steps']), 'esperado:', d['rows']*d['cols']-1)"
```

Si el laberinto es `20 x 30`, el resultado esperado es:

```text
599 esperado: 599
```

Si el laberinto es `60 x 80`, el resultado esperado es:

```text
4799 esperado: 4799
```

Esto se debe a que un arbol de expansion con `N` celdas tiene exactamente `N - 1` conexiones.
