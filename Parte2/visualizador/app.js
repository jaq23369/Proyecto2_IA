const canvas = document.querySelector("#mazeCanvas");
const ctx = canvas.getContext("2d");

const mazeSourceInput = document.querySelector("#mazeSource");
const algorithmInput = document.querySelector("#algorithm");
const speedInput = document.querySelector("#speed");
const loadBtn = document.querySelector("#loadBtn");
const solveBtn = document.querySelector("#solveBtn");
const resetBtn = document.querySelector("#resetBtn");

const statMaze = document.querySelector("#statMaze");
const statSize = document.querySelector("#statSize");
const statSearch = document.querySelector("#statSearch");
const statExplored = document.querySelector("#statExplored");
const statSteps = document.querySelector("#statSteps");
const statTime = document.querySelector("#statTime");
const panelTitle = document.querySelector("#panelTitle");
const panelSubtitle = document.querySelector("#panelSubtitle");
const statusPill = document.querySelector("#statusPill");

// Rutas absolutas desde la raiz del solver_server (sirve Parte1/salida desde el repo).
const mazeFiles = {
  prim: "/Parte1/salida/laberinto_prim.json",
  kruskal: "/Parte1/salida/laberinto_kruskal.json",
};

let maze = null;
let solution = null;
let exploreIndex = 0;
let pathIndex = 0;
let phase = "idle";
let timer = null;

function stopTimer() {
  if (timer) {
    window.clearInterval(timer);
    timer = null;
  }
}

function cellKey(row, col) {
  return `${row},${col}`;
}

function resizeCanvas() {
  const wrap = canvas.parentElement;
  const rect = wrap.getBoundingClientRect();
  const pixelRatio = window.devicePixelRatio || 1;
  canvas.width = Math.floor(rect.width * pixelRatio);
  canvas.height = Math.floor(rect.height * pixelRatio);
  ctx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
}

function draw() {
  if (!maze) return;

  const width = canvas.width / (window.devicePixelRatio || 1);
  const height = canvas.height / (window.devicePixelRatio || 1);
  const padding = 20;
  const cellSize = Math.min(
    (width - padding * 2) / maze.cols,
    (height - padding * 2) / maze.rows
  );
  const offsetX = (width - cellSize * maze.cols) / 2;
  const offsetY = (height - cellSize * maze.rows) / 2;

  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "#fcf8ef";
  ctx.fillRect(0, 0, width, height);

  const exploredSet = new Set();
  if (solution && phase !== "idle") {
    const limit =
      phase === "exploring"
        ? exploreIndex + 1
        : solution.explored.length;
    for (let i = 0; i < limit; i += 1) {
      const [row, col] = solution.explored[i];
      exploredSet.add(cellKey(row, col));
    }
  }

  for (const key of exploredSet) {
    const [row, col] = key.split(",").map(Number);
    ctx.fillStyle = "rgba(214, 169, 109, 0.38)";
    ctx.fillRect(offsetX + col * cellSize, offsetY + row * cellSize, cellSize, cellSize);
  }

  if (solution && (phase === "path" || phase === "done")) {
    const limit =
      phase === "path" ? pathIndex + 1 : solution.path.length;
    for (let i = 0; i < limit; i += 1) {
      const [row, col] = solution.path[i];
      ctx.fillStyle = "rgba(79, 125, 104, 0.55)";
      ctx.fillRect(offsetX + col * cellSize, offsetY + row * cellSize, cellSize, cellSize);
    }
  }

  const [startRow, startCol] = maze.start;
  const [endRow, endCol] = maze.end;
  ctx.fillStyle = "rgba(49, 92, 74, 0.35)";
  ctx.fillRect(
    offsetX + startCol * cellSize,
    offsetY + startRow * cellSize,
    cellSize,
    cellSize
  );
  ctx.fillStyle = "rgba(184, 95, 71, 0.35)";
  ctx.fillRect(
    offsetX + endCol * cellSize,
    offsetY + endRow * cellSize,
    cellSize,
    cellSize
  );

  ctx.strokeStyle = "#27322d";
  ctx.lineWidth = Math.max(1.25, Math.min(3, cellSize * 0.1));
  ctx.lineCap = "square";

  for (let row = 0; row < maze.rows; row += 1) {
    for (let col = 0; col < maze.cols; col += 1) {
      const x = offsetX + col * cellSize;
      const y = offsetY + row * cellSize;
      const cell = maze.walls[row][col];

      ctx.beginPath();
      if (cell.top) {
        ctx.moveTo(x, y);
        ctx.lineTo(x + cellSize, y);
      }
      if (cell.right) {
        ctx.moveTo(x + cellSize, y);
        ctx.lineTo(x + cellSize, y + cellSize);
      }
      if (cell.bottom) {
        ctx.moveTo(x + cellSize, y + cellSize);
        ctx.lineTo(x, y + cellSize);
      }
      if (cell.left) {
        ctx.moveTo(x, y + cellSize);
        ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
  }
}

function updateStats() {
  if (!maze) {
    statMaze.textContent = "—";
    statSize.textContent = "—";
    statSearch.textContent = "—";
    statExplored.textContent = "—";
    statSteps.textContent = "—";
    statTime.textContent = "—";
    return;
  }

  statMaze.textContent = mazeSourceInput.value === "prim" ? "Prim" : "Kruskal";
  statSize.textContent = `${maze.rows} x ${maze.cols}`;
  statSearch.textContent = solution ? solution.search_algorithm.toUpperCase() : "—";

  if (solution) {
    statExplored.textContent = `${solution.stats.nodes_explored}`;
    statSteps.textContent = `${solution.stats.path_steps}`;
    statTime.textContent = `${solution.stats.time_ms} ms`;
  } else {
    statExplored.textContent = "—";
    statSteps.textContent = "—";
    statTime.textContent = "—";
  }
}

async function loadMazeOnly() {
  stopTimer();
  statusPill.textContent = "Cargando";
  solution = null;
  phase = "idle";
  exploreIndex = 0;
  pathIndex = 0;

  try {
    const url = mazeFiles[mazeSourceInput.value];
    const response = await fetch(url, { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    maze = await response.json();
    panelTitle.textContent = "Laberinto cargado";
    panelSubtitle.textContent =
      "Presiona Resolver para ejecutar la busqueda en el servidor y animar la exploracion.";
    statusPill.textContent = "Listo";
    updateStats();
    resizeCanvas();
    draw();
  } catch (error) {
    statusPill.textContent = "Error al cargar";
    panelTitle.textContent = "No se pudo cargar el JSON";
    panelSubtitle.textContent =
      "Verifica que exista Parte1/salida y que este servidor sea solver_server.py en la raiz de Parte2.";
    maze = null;
    updateStats();
    draw();
  }
}

function beginExplorationAnimation() {
  if (!solution) return;
  stopTimer();
  phase = "exploring";
  exploreIndex = 0;
  pathIndex = 0;
  statusPill.textContent = "Explorando";
  draw();

  const delay = Math.max(1, 120 - Number(speedInput.value));
  timer = window.setInterval(() => {
    if (exploreIndex >= solution.explored.length - 1) {
      stopTimer();
      beginPathAnimation();
      return;
    }
    exploreIndex += 1;
    draw();
  }, delay);
}

function beginPathAnimation() {
  if (!solution || solution.path.length === 0) {
    phase = "done";
    statusPill.textContent = "Sin camino";
    draw();
    return;
  }

  phase = "path";
  pathIndex = 0;
  statusPill.textContent = "Mostrando camino";
  draw();

  const delay = Math.max(1, 120 - Number(speedInput.value));
  timer = window.setInterval(() => {
    if (pathIndex >= solution.path.length - 1) {
      stopTimer();
      phase = "done";
      statusPill.textContent = "Completado";
      draw();
      return;
    }
    pathIndex += 1;
    draw();
  }, delay);
}

async function solveMaze() {
  if (!maze) {
    await loadMazeOnly();
    if (!maze) return;
  }

  stopTimer();
  statusPill.textContent = "Resolviendo";
  const params = new URLSearchParams({
    source: mazeSourceInput.value,
    algorithm: algorithmInput.value,
  });

  try {
    const response = await fetch(`/api/solve?${params.toString()}`);
    const payload = await response.json();
    if (!payload.ok) throw new Error(payload.error || "Respuesta invalida");

    solution = {
      explored: payload.explored,
      path: payload.path,
      search_algorithm: payload.search_algorithm,
      stats: payload.stats,
    };

    panelTitle.textContent = "Resultado listo";
    panelSubtitle.textContent = `Generador: ${payload.maze_algorithm || "—"} · Busqueda: ${payload.search_algorithm}`;
    updateStats();
    exploreIndex = 0;
    pathIndex = 0;
    phase = "idle";
    draw();
    beginExplorationAnimation();
  } catch (error) {
    statusPill.textContent = "Error API";
    panelTitle.textContent = "No se pudo resolver";
    panelSubtitle.textContent =
      "Levanta Parte2 con python solver_server.py y abre http://localhost:8001/visualizador/";
    solution = null;
    updateStats();
    draw();
  }
}

function resetAnimation() {
  if (!solution) return;
  stopTimer();
  exploreIndex = 0;
  pathIndex = 0;
  phase = "idle";
  statusPill.textContent = "Listo";
  draw();
  beginExplorationAnimation();
}

loadBtn.addEventListener("click", loadMazeOnly);
solveBtn.addEventListener("click", solveMaze);
resetBtn.addEventListener("click", resetAnimation);
mazeSourceInput.addEventListener("change", loadMazeOnly);
window.addEventListener("resize", () => {
  resizeCanvas();
  draw();
});

loadMazeOnly();
