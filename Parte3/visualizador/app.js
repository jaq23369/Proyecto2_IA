const statScenarios = document.querySelector("#statScenarios");
const statSize = document.querySelector("#statSize");
const statGenerator = document.querySelector("#statGenerator");
const statSeed = document.querySelector("#statSeed");
const scenarioSelect = document.querySelector("#scenarioSelect");
const reloadBtn = document.querySelector("#reloadBtn");
const statusText = document.querySelector("#statusText");
const summaryBody = document.querySelector("#summaryBody");
const scenarioTitle = document.querySelector("#scenarioTitle");
const scenarioMeta = document.querySelector("#scenarioMeta");
const scenarioBody = document.querySelector("#scenarioBody");
const algorithmSelect = document.querySelector("#algorithmSelect");
const replayStatus = document.querySelector("#replayStatus");
const playBtn = document.querySelector("#playBtn");
const resetBtn = document.querySelector("#resetBtn");
const speedRange = document.querySelector("#speedRange");
const mazeCanvas = document.querySelector("#mazeCanvas");
const replayAlgorithm = document.querySelector("#replayAlgorithm");
const replayRank = document.querySelector("#replayRank");
const replayNodes = document.querySelector("#replayNodes");
const replaySteps = document.querySelector("#replaySteps");
const replayTime = document.querySelector("#replayTime");

const ctx = mazeCanvas.getContext("2d");

let results = null;
let selectedScenario = null;
let selectedMaze = null;
let replayPath = [];
let animationFrame = null;
let replayStartedAt = 0;
let pausedProgress = 0;
let replayProgress = 0;
let isPlaying = false;
let useRelativeFiles = false;

function formatNumber(value, digits = 2) {
  if (typeof value !== "number") return value;
  return value.toLocaleString("es-GT", {
    minimumFractionDigits: 0,
    maximumFractionDigits: digits,
  });
}

function algorithmName(value) {
  if (value === "astar") return "A*";
  return value.toUpperCase();
}

function algorithmExplanation(value) {
  const explanations = {
    bfs: "BFS compara bien rutas cortas, pero suele explorar muchas celdas.",
    dfs: "DFS avanza profundo y puede llegar rapido, aunque no prioriza la ruta mas directa.",
    ucs: "UCS ordena por costo acumulado; en este laberinto todos los pasos cuestan igual.",
    astar: "A* usa la distancia a la meta para enfocar mejor la busqueda.",
  };
  return explanations[value] || "Replay preparado con los resultados guardados.";
}

function renderSummary() {
  summaryBody.innerHTML = "";
  for (const item of results.summary) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td class="${item.overall_rank === 1 ? "rank-one" : ""}">${item.overall_rank}</td>
      <td>${algorithmName(item.algorithm)}</td>
      <td>${formatNumber(item.avg_rank, 4)}</td>
      <td>${formatNumber(item.avg_nodes_explored, 2)}</td>
      <td>${formatNumber(item.avg_path_steps, 2)}</td>
      <td>${formatNumber(item.avg_time_ms, 4)} ms</td>
      <td>${item.best_rank_count}</td>
    `;
    summaryBody.appendChild(row);
  }
}

function renderScenarioOptions() {
  scenarioSelect.innerHTML = "";
  for (const scenario of results.scenarios) {
    const option = document.createElement("option");
    option.value = String(scenario.scenario);
    option.textContent = `Escenario ${scenario.scenario} (${scenario.generator})`;
    scenarioSelect.appendChild(option);
  }
}

function renderScenario() {
  const selected = Number(scenarioSelect.value || results.scenarios[0].scenario);
  const scenario = results.scenarios.find((item) => item.scenario === selected);
  if (!scenario) return;
  selectedScenario = scenario;

  scenarioTitle.textContent = `Escenario ${scenario.scenario}`;
  scenarioMeta.textContent =
    `Generador ${scenario.generator} · Inicio ${scenario.start.join(", ")} · ` +
    `Fin ${scenario.end.join(", ")} · Distancia Manhattan ${scenario.manhattan_distance}`;

  scenarioBody.innerHTML = "";
  const rows = [...scenario.results].sort((a, b) => a.rank - b.rank);
  for (const item of rows) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td class="${item.rank === 1 ? "rank-one" : ""}">${item.rank}</td>
      <td>${algorithmName(item.algorithm)}</td>
      <td>${item.found ? "Si" : "No"}</td>
      <td>${formatNumber(item.nodes_explored, 0)}</td>
      <td>${formatNumber(item.path_steps, 0)}</td>
      <td>${formatNumber(item.time_ms, 4)} ms</td>
    `;
    scenarioBody.appendChild(row);
  }

  loadScenarioMaze();
}

function renderConfig() {
  const config = results.config;
  statScenarios.textContent = config.total_scenarios;
  statSize.textContent = `${config.rows} x ${config.cols}`;
  statGenerator.textContent = config.generator;
  statSeed.textContent = config.seed;
}

async function loadResults() {
  statusText.textContent = "Cargando resultados...";
  try {
    let response = null;
    try {
      response = await fetch("/api/results", { cache: "no-store" });
    } catch (error) {
      useRelativeFiles = true;
      response = await fetch("../salida/resultados.json", { cache: "no-store" });
    }
    if (!response.ok) {
      useRelativeFiles = true;
      response = await fetch("../salida/resultados.json", { cache: "no-store" });
    }
    const payload = await response.json();
    if (payload.ok === false) throw new Error(payload.error || "Respuesta invalida");

    results = payload;
    renderConfig();
    renderSummary();
    renderScenarioOptions();
    renderScenario();
    statusText.textContent =
      "Ranking por solucion, longitud de camino, nodos explorados y tiempo.";
  } catch (error) {
    statusText.innerHTML =
      `<span class="error">${error.message}. Abre el visualizador desde python comparison_server.py en Parte3.</span>`;
    replayStatus.innerHTML =
      `<span class="error">No se pudieron cargar los resultados guardados.</span>`;
  }
}

function mazeUrl(scenario) {
  const relativePath = scenario.maze_file.replace(/^Parte3\//, "");
  if (useRelativeFiles) return `../${relativePath}`;
  return `/${relativePath}`;
}

function cellKey(cell) {
  return `${cell[0]},${cell[1]}`;
}

function passableNeighbors(maze, row, col) {
  const walls = maze.walls[row][col];
  const neighbors = [];
  if (!walls.top && row > 0) neighbors.push([row - 1, col]);
  if (!walls.right && col < maze.cols - 1) neighbors.push([row, col + 1]);
  if (!walls.bottom && row < maze.rows - 1) neighbors.push([row + 1, col]);
  if (!walls.left && col > 0) neighbors.push([row, col - 1]);
  return neighbors;
}

function reconstructPath(maze) {
  const start = maze.start;
  const end = maze.end;
  const queue = [start];
  const parent = new Map([[cellKey(start), null]]);

  for (let index = 0; index < queue.length; index += 1) {
    const current = queue[index];
    if (current[0] === end[0] && current[1] === end[1]) break;

    for (const next of passableNeighbors(maze, current[0], current[1])) {
      const key = cellKey(next);
      if (!parent.has(key)) {
        parent.set(key, current);
        queue.push(next);
      }
    }
  }

  if (!parent.has(cellKey(end))) return [];

  const path = [];
  let current = end;
  while (current) {
    path.push(current);
    current = parent.get(cellKey(current));
  }
  return path.reverse();
}

function currentResult() {
  if (!selectedScenario) return null;
  return selectedScenario.results.find((item) => item.algorithm === algorithmSelect.value) || null;
}

function drawMaze(progress = 0) {
  ctx.clearRect(0, 0, mazeCanvas.width, mazeCanvas.height);

  ctx.fillStyle = "#fffdf8";
  ctx.fillRect(0, 0, mazeCanvas.width, mazeCanvas.height);

  if (!selectedMaze) {
    ctx.strokeStyle = "#d7ddd3";
    ctx.lineWidth = 2;
    ctx.strokeRect(12, 12, mazeCanvas.width - 24, mazeCanvas.height - 24);
    ctx.fillStyle = "#69736c";
    ctx.font = "18px system-ui";
    ctx.fillText("Preparando replay del laberinto...", 32, 52);
    return;
  }

  const rows = selectedMaze.rows;
  const cols = selectedMaze.cols;
  const padding = 18;
  const cellSize = Math.min(
    (mazeCanvas.width - padding * 2) / cols,
    (mazeCanvas.height - padding * 2) / rows
  );
  const gridWidth = cellSize * cols;
  const gridHeight = cellSize * rows;
  const offsetX = (mazeCanvas.width - gridWidth) / 2;
  const offsetY = (mazeCanvas.height - gridHeight) / 2;

  const visiblePathCells = Math.floor(replayPath.length * progress);
  ctx.fillStyle = "rgba(61, 115, 95, 0.26)";
  for (let index = 0; index < visiblePathCells; index += 1) {
    const [row, col] = replayPath[index];
    ctx.fillRect(
      offsetX + col * cellSize + 1,
      offsetY + row * cellSize + 1,
      Math.max(1, cellSize - 2),
      Math.max(1, cellSize - 2)
    );
  }

  if (visiblePathCells > 1) {
    ctx.strokeStyle = "#3d735f";
    ctx.lineWidth = Math.max(2, cellSize * 0.38);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.beginPath();
    replayPath.slice(0, visiblePathCells).forEach(([row, col], index) => {
      const x = offsetX + col * cellSize + cellSize / 2;
      const y = offsetY + row * cellSize + cellSize / 2;
      if (index === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
  }

  ctx.strokeStyle = "#24302b";
  ctx.lineWidth = Math.max(1, cellSize * 0.12);
  ctx.beginPath();
  for (let row = 0; row < rows; row += 1) {
    for (let col = 0; col < cols; col += 1) {
      const x = offsetX + col * cellSize;
      const y = offsetY + row * cellSize;
      const walls = selectedMaze.walls[row][col];
      if (walls.top) {
        ctx.moveTo(x, y);
        ctx.lineTo(x + cellSize, y);
      }
      if (walls.right) {
        ctx.moveTo(x + cellSize, y);
        ctx.lineTo(x + cellSize, y + cellSize);
      }
      if (walls.bottom) {
        ctx.moveTo(x, y + cellSize);
        ctx.lineTo(x + cellSize, y + cellSize);
      }
      if (walls.left) {
        ctx.moveTo(x, y);
        ctx.lineTo(x, y + cellSize);
      }
    }
  }
  ctx.stroke();

  drawMarker(selectedMaze.start, "#2f7d57", offsetX, offsetY, cellSize);
  drawMarker(selectedMaze.end, "#a65f3b", offsetX, offsetY, cellSize);
}

function drawMarker(cell, color, offsetX, offsetY, cellSize) {
  const [row, col] = cell;
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.arc(
    offsetX + col * cellSize + cellSize / 2,
    offsetY + row * cellSize + cellSize / 2,
    Math.max(3, cellSize * 0.32),
    0,
    Math.PI * 2
  );
  ctx.fill();
}

function updateReplayMetrics(progress = pausedProgress) {
  const result = currentResult();
  if (!result) return;

  replayAlgorithm.textContent = algorithmName(result.algorithm);
  replayRank.textContent = `#${result.rank}`;
  replayNodes.textContent = formatNumber(Math.round(result.nodes_explored * progress), 0);
  replaySteps.textContent = formatNumber(Math.round(result.path_steps * progress), 0);
  replayTime.textContent = `${formatNumber(result.time_ms * progress, 4)} ms`;
}

function setReplayStatus() {
  const result = currentResult();
  if (!selectedMaze || !result) return;
  replayStatus.textContent =
    `${algorithmExplanation(result.algorithm)} Replay con metricas precalculadas y ruta reconstruida para explicar el caso: ` +
    `${result.nodes_explored} nodos, ${result.path_steps} pasos, ${result.time_ms} ms.`;
}

function resetReplay() {
  if (animationFrame) cancelAnimationFrame(animationFrame);
  animationFrame = null;
  isPlaying = false;
  pausedProgress = 0;
  replayProgress = 0;
  playBtn.textContent = "Reproducir";
  drawMaze(0);
  updateReplayMetrics(0);
  setReplayStatus();
}

function animateReplay(timestamp) {
  if (!replayStartedAt) replayStartedAt = timestamp;
  const speed = Number(speedRange.value);
  const duration = Math.max(900, 5200 - speed * 500);
  const progress = Math.min(1, pausedProgress + (timestamp - replayStartedAt) / duration);
  replayProgress = progress;

  drawMaze(progress);
  updateReplayMetrics(progress);

  if (progress < 1 && isPlaying) {
    animationFrame = requestAnimationFrame(animateReplay);
    return;
  }

  pausedProgress = progress;
  isPlaying = false;
  playBtn.textContent = progress >= 1 ? "Repetir" : "Reproducir";
}

function toggleReplay() {
  if (!selectedMaze) return;

  if (isPlaying) {
    if (animationFrame) cancelAnimationFrame(animationFrame);
    animationFrame = null;
    isPlaying = false;
    pausedProgress = replayProgress;
    playBtn.textContent = "Reproducir";
    return;
  }

  if (pausedProgress >= 1) pausedProgress = 0;
  replayStartedAt = 0;
  isPlaying = true;
  playBtn.textContent = "Pausar";
  animationFrame = requestAnimationFrame(animateReplay);
}

async function loadScenarioMaze() {
  if (!selectedScenario) return;

  selectedMaze = null;
  replayPath = [];
  resetReplay();
  replayStatus.textContent = "Cargando laberinto guardado...";
  try {
    const response = await fetch(mazeUrl(selectedScenario), { cache: "no-store" });
    selectedMaze = await response.json();
    replayPath = reconstructPath(selectedMaze);
    resetReplay();
  } catch (error) {
    selectedMaze = null;
    replayPath = [];
    replayStatus.innerHTML = `<span class="error">No se pudo cargar el laberinto: ${error.message}</span>`;
    drawMaze(0);
  }
}

scenarioSelect.addEventListener("change", renderScenario);
algorithmSelect.addEventListener("change", resetReplay);
playBtn.addEventListener("click", toggleReplay);
resetBtn.addEventListener("click", resetReplay);
reloadBtn.addEventListener("click", loadResults);

drawMaze(0);
loadResults();
