const canvas = document.querySelector("#mazeCanvas");
const ctx = canvas.getContext("2d");

const algorithmInput = document.querySelector("#algorithm");
const rowsInput = document.querySelector("#rows");
const colsInput = document.querySelector("#cols");
const speedInput = document.querySelector("#speed");
const loadBtn = document.querySelector("#loadBtn");
const generateBtn = document.querySelector("#generateBtn");
const playBtn = document.querySelector("#playBtn");
const pauseBtn = document.querySelector("#pauseBtn");
const statAlgorithm = document.querySelector("#statAlgorithm");
const statSize = document.querySelector("#statSize");
const statSteps = document.querySelector("#statSteps");
const mazeTitle = document.querySelector("#mazeTitle");
const mazeSubtitle = document.querySelector("#mazeSubtitle");
const statusPill = document.querySelector("#statusPill");

const directions = {
  top: [-1, 0],
  right: [0, 1],
  bottom: [1, 0],
  left: [0, -1],
};

const opposite = {
  top: "bottom",
  right: "left",
  bottom: "top",
  left: "right",
};

let maze = null;
let visibleWalls = [];
let visited = new Set();
let stepIndex = 0;
let timer = null;

const savedMazeFiles = {
  kruskal: "../salida/laberinto_kruskal.json",
  prim: "../salida/laberinto_prim.json",
};

function createRng(seed) {
  let value = seed % 2147483647;
  if (value <= 0) value += 2147483646;
  return () => {
    value = (value * 16807) % 2147483647;
    return (value - 1) / 2147483646;
  };
}

function makeEmptyMaze(rows, cols) {
  return Array.from({ length: rows }, () =>
    Array.from({ length: cols }, () => ({
      top: true,
      right: true,
      bottom: true,
      left: true,
    }))
  );
}

class UnionFind {
  constructor(rows, cols) {
    this.parent = new Map();
    this.rank = new Map();
    for (let row = 0; row < rows; row += 1) {
      for (let col = 0; col < cols; col += 1) {
        const key = `${row},${col}`;
        this.parent.set(key, key);
        this.rank.set(key, 0);
      }
    }
  }

  find(key) {
    const parent = this.parent.get(key);
    if (parent !== key) {
      this.parent.set(key, this.find(parent));
    }
    return this.parent.get(key);
  }

  union(a, b) {
    const rootA = this.find(a);
    const rootB = this.find(b);
    if (rootA === rootB) return false;

    const rankA = this.rank.get(rootA);
    const rankB = this.rank.get(rootB);

    if (rankA < rankB) {
      this.parent.set(rootA, rootB);
    } else if (rankA > rankB) {
      this.parent.set(rootB, rootA);
    } else {
      this.parent.set(rootB, rootA);
      this.rank.set(rootA, rankA + 1);
    }

    return true;
  }
}

function adjacentDirection(a, b) {
  const [rowA, colA] = a;
  const [rowB, colB] = b;
  const delta = [rowB - rowA, colB - colA];
  return Object.entries(directions).find(
    ([, candidate]) => candidate[0] === delta[0] && candidate[1] === delta[1]
  )[0];
}

function removeWall(walls, cell, neighbor) {
  const [row, col] = cell;
  const [nextRow, nextCol] = neighbor;
  const direction = adjacentDirection(cell, neighbor);
  walls[row][col][direction] = false;
  walls[nextRow][nextCol][opposite[direction]] = false;
  return direction;
}

function shuffle(items, rng) {
  const result = [...items];
  for (let index = result.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(rng() * (index + 1));
    [result[index], result[swapIndex]] = [result[swapIndex], result[index]];
  }
  return result;
}

function generateKruskal(rows, cols, seed) {
  const rng = createRng(seed);
  const walls = makeEmptyMaze(rows, cols);
  const unionFind = new UnionFind(rows, cols);
  const candidates = [];
  const steps = [];

  for (let row = 0; row < rows; row += 1) {
    for (let col = 0; col < cols; col += 1) {
      if (col + 1 < cols) candidates.push([[row, col], [row, col + 1]]);
      if (row + 1 < rows) candidates.push([[row, col], [row + 1, col]]);
    }
  }

  for (const [cell, neighbor] of shuffle(candidates, rng)) {
    if (unionFind.union(cell.join(","), neighbor.join(","))) {
      const direction = removeWall(walls, cell, neighbor);
      steps.push({ cell, neighbor, direction });
    }
  }

  return { algorithm: "kruskal", rows, cols, seed, walls, steps };
}

function getNeighbors(rows, cols, cell) {
  const [row, col] = cell;
  return Object.values(directions)
    .map(([dr, dc]) => [row + dr, col + dc])
    .filter(([nextRow, nextCol]) => {
      return nextRow >= 0 && nextRow < rows && nextCol >= 0 && nextCol < cols;
    });
}

function generatePrim(rows, cols, seed) {
  const rng = createRng(seed);
  const walls = makeEmptyMaze(rows, cols);
  const start = [Math.floor(rng() * rows), Math.floor(rng() * cols)];
  const visitedCells = new Set([start.join(",")]);
  const frontier = [];
  const steps = [];

  function addFrontier(cell) {
    for (const neighbor of getNeighbors(rows, cols, cell)) {
      if (!visitedCells.has(neighbor.join(","))) frontier.push([cell, neighbor]);
    }
  }

  addFrontier(start);

  while (frontier.length > 0 && visitedCells.size < rows * cols) {
    const index = Math.floor(rng() * frontier.length);
    const [cell, neighbor] = frontier.splice(index, 1)[0];
    if (visitedCells.has(neighbor.join(","))) continue;

    const direction = removeWall(walls, cell, neighbor);
    visitedCells.add(neighbor.join(","));
    steps.push({ cell, neighbor, direction });
    addFrontier(neighbor);
  }

  return { algorithm: "prim", rows, cols, seed, walls, steps };
}

function resetVisibleState() {
  visibleWalls = makeEmptyMaze(maze.rows, maze.cols);
  visited = new Set(["0,0"]);
  stepIndex = 0;
  rowsInput.value = maze.rows;
  colsInput.value = maze.cols;
}

function generateMaze() {
  stopAnimation("Listo");
  const rows = Number(rowsInput.value);
  const cols = Number(colsInput.value);
  const seed = Date.now() % 100000;

  maze =
    algorithmInput.value === "kruskal"
      ? generateKruskal(rows, cols, seed)
      : generatePrim(rows, cols, seed);

  resetVisibleState();
  updateText();
  resizeCanvas();
  draw();
}

async function generateAndSaveMaze() {
  stopAnimation("Generando");
  const rows = Number(rowsInput.value);
  const cols = Number(colsInput.value);
  const seed = Date.now() % 100000;

  try {
    const params = new URLSearchParams({ rows, cols, seed });
    const response = await fetch(`/api/generate?${params.toString()}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    await response.json();
    statusPill.textContent = "JSON guardado";
    await loadSavedMaze();
  } catch (error) {
    statusPill.textContent = "Ejemplo temporal";
    generateMaze();
  }
}

async function loadSavedMaze() {
  stopAnimation("Cargando");
  const algorithm = algorithmInput.value;

  try {
    const response = await fetch(savedMazeFiles[algorithm], { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    maze = await response.json();
    resetVisibleState();
    updateText();
    resizeCanvas();
    draw();
    statusPill.textContent = "JSON cargado";
  } catch (error) {
    statusPill.textContent = "Usando ejemplo";
    generateMaze();
  }
}

function updateText() {
  const isKruskal = maze.algorithm === "kruskal";
  const name = isKruskal ? "Kruskal" : "Prim";
  statAlgorithm.textContent = name;
  statSize.textContent = `${maze.rows} x ${maze.cols}`;
  statSteps.textContent = `${stepIndex} / ${maze.steps.length}`;
  mazeTitle.textContent = name;
  mazeSubtitle.textContent = isKruskal
    ? "Conecta componentes evitando ciclos."
    : "Expande el laberinto desde una frontera aleatoria.";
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

  for (const key of visited) {
    const [row, col] = key.split(",").map(Number);
    ctx.fillStyle = "rgba(214, 169, 109, 0.34)";
    ctx.fillRect(offsetX + col * cellSize, offsetY + row * cellSize, cellSize, cellSize);
  }

  if (stepIndex > 0) {
    const last = maze.steps[stepIndex - 1];
    for (const cell of [last.cell, last.neighbor]) {
      const [row, col] = cell;
      ctx.fillStyle = "rgba(184, 95, 71, 0.42)";
      ctx.fillRect(offsetX + col * cellSize, offsetY + row * cellSize, cellSize, cellSize);
    }
  }

  ctx.strokeStyle = "#27322d";
  ctx.lineWidth = Math.max(1.25, Math.min(3, cellSize * 0.1));
  ctx.lineCap = "square";

  for (let row = 0; row < maze.rows; row += 1) {
    for (let col = 0; col < maze.cols; col += 1) {
      const x = offsetX + col * cellSize;
      const y = offsetY + row * cellSize;
      const cell = visibleWalls[row][col];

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

  statSteps.textContent = `${stepIndex} / ${maze.steps.length}`;
}

function applyStep() {
  if (stepIndex >= maze.steps.length) {
    stopAnimation("Completado");
    return;
  }

  const step = maze.steps[stepIndex];
  removeWall(visibleWalls, step.cell, step.neighbor);
  visited.add(step.cell.join(","));
  visited.add(step.neighbor.join(","));
  stepIndex += 1;
  draw();
}

function play() {
  if (!maze || timer) return;
  statusPill.textContent = "Animando";
  const delay = Math.max(8, 105 - Number(speedInput.value));
  timer = window.setInterval(applyStep, delay);
}

function stopAnimation(status = "Pausado") {
  if (timer) {
    window.clearInterval(timer);
    timer = null;
  }
  statusPill.textContent = status;
}

loadBtn.addEventListener("click", loadSavedMaze);
generateBtn.addEventListener("click", generateAndSaveMaze);
playBtn.addEventListener("click", play);
pauseBtn.addEventListener("click", () => stopAnimation());
algorithmInput.addEventListener("change", loadSavedMaze);
window.addEventListener("resize", () => {
  resizeCanvas();
  draw();
});

loadSavedMaze();
