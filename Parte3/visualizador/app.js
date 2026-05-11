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

let results = null;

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
    const response = await fetch("/api/results", { cache: "no-store" });
    const payload = await response.json();
    if (!payload.ok) throw new Error(payload.error || "Respuesta invalida");

    results = payload;
    renderConfig();
    renderSummary();
    renderScenarioOptions();
    renderScenario();
    statusText.textContent =
      "Ranking por solucion, longitud de camino, nodos explorados y tiempo.";
  } catch (error) {
    statusText.innerHTML =
      `<span class="error">${error.message}. Ejecuta python main.py en Parte3.</span>`;
  }
}

scenarioSelect.addEventListener("change", renderScenario);
reloadBtn.addEventListener("click", loadResults);

loadResults();
