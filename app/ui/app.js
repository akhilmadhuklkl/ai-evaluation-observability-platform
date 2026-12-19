const runsElement = document.querySelector("#runs");
const statusElement = document.querySelector("#status");
const countElement = document.querySelector("#run-count");
const detailsElement = document.querySelector("#details");

const formatDate = (value) => value ? new Date(value).toLocaleString() : "Unknown time";

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response.json();
}

function renderRunCard(run) {
  const button = document.createElement("button");
  button.className = "run-card";
  button.dataset.runId = run.run_id;
  button.innerHTML = `<strong>${run.application}</strong><small>${run.dataset_id} · ${formatDate(run.started_at)}</small>`;
  button.addEventListener("click", () => selectRun(run, button));
  return button;
}

function metricCard(label, value, className = "") {
  return `<div class="metric"><span class="metric-label">${label}</span><span class="metric-value ${className}">${value}</span></div>`;
}

async function selectRun(run, button) {
  document.querySelectorAll(".run-card").forEach((item) => item.classList.remove("selected"));
  button.classList.add("selected");
  try {
    const traces = await fetchJson(`/api/runs/${run.run_id}/traces`);
    const passed = run.scores.filter((score) => score.passed).length;
    const total = run.scores.length;
    const average = total ? run.scores.reduce((sum, score) => sum + score.value, 0) / total : 0;
    detailsElement.className = "panel details-panel";
    detailsElement.innerHTML = `<p class="eyebrow">TRACE INSPECTION</p><h2>${run.application}</h2><p>${run.dataset_id} · version ${run.dataset_version} · ${formatDate(run.started_at)}</p><div class="metric-grid">${metricCard("Average score", average.toFixed(3))}${metricCard("Scores passed", `${passed}/${total}`, passed === total ? "pass" : "fail")}${metricCard("Traces", traces.length)}${metricCard("Git commit", (run.git_commit || "unknown").slice(0, 8))}</div><h3>Traces</h3><div class="trace-list">${traces.map((trace) => `<details class="trace-card"><summary>${trace.case_id} · ${trace.question}</summary><p>${trace.response?.answer || "No response"}</p><pre>${JSON.stringify(trace.events, null, 2)}</pre></details>`).join("")}</div>`;
  } catch (error) {
    detailsElement.innerHTML = `<p class="fail">${error.message}</p>`;
  }
}

async function loadRuns() {
  statusElement.textContent = "Loading runs…";
  try {
    const runs = await fetchJson("/api/runs?limit=100");
    runsElement.replaceChildren(...runs.map(renderRunCard));
    countElement.textContent = `${runs.length} run${runs.length === 1 ? "" : "s"}`;
    statusElement.textContent = runs.length ? "Select a run to inspect details." : "No evaluation runs yet.";
  } catch (error) {
    statusElement.textContent = error.message;
  }
}

document.querySelector("#refresh-button").addEventListener("click", loadRuns);
loadRuns();
