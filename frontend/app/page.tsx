"use client";

import { useEffect, useState } from "react";
import FeedbackPanel from "./FeedbackPanel";

type Run = {
  run_id: string;
  application: string;
  dataset_id: string;
  dataset_version: string;
  started_at: string;
  git_commit?: string | null;
  scores: { metric: string; value: number; passed: boolean }[];
};

type Trace = { case_id: string; question: string; response?: { answer?: string }; events: unknown[] };
type CatalogItem = { application?: string; dataset_id?: string; run_count: number };

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8100";

function QualityTrend({ runs }: { runs: Run[] }) {
  const points = [...runs].reverse().slice(-12).map((run, index) => ({
    x: 30 + index * (540 / Math.max(1, Math.min(11, runs.length - 1))),
    y: 170 - (run.scores.length ? run.scores.reduce((sum, score) => sum + score.value, 0) / run.scores.length : 0) * 130,
    label: run.dataset_id,
  }));
  const path = points.map((point, index) => `${index === 0 ? "M" : "L"}${point.x},${point.y}`).join(" ");
  return <section className="trend-card panel"><div className="heading"><div><p className="eyebrow">RUN TREND</p><h2>Quality over time</h2></div><span>last {points.length} runs</span></div>{points.length < 2 ? <p className="muted">Run at least two evaluations to see a quality trend.</p> : <svg className="trend-chart" viewBox="0 0 600 205" role="img" aria-label="Average quality score trend"><line x1="30" y1="40" x2="570" y2="40" /><line x1="30" y1="105" x2="570" y2="105" /><line x1="30" y1="170" x2="570" y2="170" /><text x="2" y="44">1.0</text><text x="2" y="109">0.5</text><text x="8" y="174">0.0</text><path d={path} /><g>{points.map((point, index) => <circle key={`${point.x}-${index}`} cx={point.x} cy={point.y} r="4"><title>{point.label}</title></circle>)}</g></svg>}</section>;
}

export default function Dashboard() {
  const [runs, setRuns] = useState<Run[]>([]);
  const [selected, setSelected] = useState<Run | null>(null);
  const [traces, setTraces] = useState<Trace[]>([]);
  const [baselineId, setBaselineId] = useState("");
  const [comparison, setComparison] = useState<{ metric: string; delta: number; passed: boolean; baseline_value: number; candidate_value: number }[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [backendStatus, setBackendStatus] = useState<"checking" | "online" | "offline">("checking");
  const [runSearch, setRunSearch] = useState("");
  const [copiedRunId, setCopiedRunId] = useState(false);
  const [loadingRuns, setLoadingRuns] = useState(false);
  const [applicationFilter, setApplicationFilter] = useState("");
  const [datasetFilter, setDatasetFilter] = useState("");
  const [applications, setApplications] = useState<CatalogItem[]>([]);
  const [datasets, setDatasets] = useState<CatalogItem[]>([]);

  async function loadRuns() {
    setLoadingRuns(true);
    try {
      const [runsResponse, applicationsResponse, datasetsResponse] = await Promise.all([
        fetch(`${apiUrl}/api/runs?limit=100`),
        fetch(`${apiUrl}/api/applications?limit=100`),
        fetch(`${apiUrl}/api/datasets?limit=100`),
      ]);
      if (!runsResponse.ok || !applicationsResponse.ok || !datasetsResponse.ok) throw new Error("Unable to load dashboard data");
      const loadedRuns = await runsResponse.json() as Run[];
      setRuns(loadedRuns);
      setApplications(await applicationsResponse.json() as CatalogItem[]);
      setDatasets(await datasetsResponse.json() as CatalogItem[]);
      if (!selected && loadedRuns.length > 0) void selectRun(loadedRuns[0]);
      setError(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to load runs");
    } finally {
      setLoadingRuns(false);
    }
  }

  async function selectRun(run: Run) {
    setSelected(null);
    setTraces([]);
    try {
      const response = await fetch(`${apiUrl}/api/runs/${run.run_id}/traces`);
      if (!response.ok) throw new Error(`Unable to load traces (${response.status})`);
      setTraces(await response.json());
      setSelected(run);
      setError(null);
      setComparison([]);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to load traces");
    }
  }
  async function compareWithBaseline() {
    if (!selected || !baselineId) return;
    const response = await fetch(`${apiUrl}/api/runs/${selected.run_id}/compare/${baselineId}`);
    if (response.ok) {
      setComparison(await response.json());
      window.open(`/runs/${selected.run_id}/regressions/${baselineId}`, "_blank", "noopener,noreferrer");
    }
  }

  async function exportRun() {
    if (!selected) return;
    const response = await fetch(`${apiUrl}/api/runs/${selected.run_id}`);
    if (!response.ok) return;
    const blob = new Blob([JSON.stringify(await response.json(), null, 2)], { type: "application/json" });
    const link = document.createElement("a"); link.href = URL.createObjectURL(blob); link.download = `${selected.dataset_id}-${selected.run_id}.json`; link.click(); URL.revokeObjectURL(link.href);
  }

  async function copyRunId() {
    if (!selected) return;
    await navigator.clipboard.writeText(selected.run_id);
    setCopiedRunId(true);
    window.setTimeout(() => setCopiedRunId(false), 1600);
  }

  // The initial fetch synchronizes the client dashboard with the backend API.
  // eslint-disable-next-line react-hooks/set-state-in-effect, react-hooks/exhaustive-deps
  useEffect(() => { void loadRuns(); }, []);

  async function checkBackend() { setBackendStatus("checking"); try { const response = await fetch(`${apiUrl}/health`); if (!response.ok) throw new Error(); setBackendStatus("online"); } catch { setBackendStatus("offline"); } }

  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { void checkBackend(); }, []);

  const average = selected?.scores.length
    ? selected.scores.reduce((sum, score) => sum + score.value, 0) / selected.scores.length
    : 0;
  const groupedMetrics = selected?.scores.reduce<Record<string, { total: number; passed: number; average: number }>>((groups, score) => {
    const current = groups[score.metric] ?? { total: 0, passed: 0, average: 0 };
    current.total += 1;
    current.passed += score.passed ? 1 : 0;
    current.average += score.value;
    groups[score.metric] = current;
    return groups;
  }, {}) ?? {};
  const applicationOptions = [...new Set(runs.map((run) => run.application))];
  const datasetOptions = [...new Set(runs.map((run) => run.dataset_id))];
  const filteredRuns = runs.filter((run) => (!applicationFilter || run.application === applicationFilter) && (!datasetFilter || run.dataset_id === datasetFilter));
  const visibleRuns = filteredRuns.filter((run) => `${run.application} ${run.dataset_id} ${run.run_id}`.toLowerCase().includes(runSearch.toLowerCase()));
  const passedScores = filteredRuns.flatMap((run) => run.scores);
  const passRate = passedScores.length ? passedScores.filter((score) => score.passed).length / passedScores.length : 0;
  const overviewMetrics = Object.entries(filteredRuns.flatMap((run) => run.scores).reduce<Record<string, { total: number; passed: number; value: number }>>((groups, score) => {
    const current = groups[score.metric] ?? { total: 0, passed: 0, value: 0 };
    current.total += 1;
    current.passed += score.passed ? 1 : 0;
    current.value += score.value;
    groups[score.metric] = current;
    return groups;
  }, {}));

  return (
    <main className="shell">
      <header className="topbar"><div className="brand"><div className="brand-mark">✦</div><div><p className="eyebrow">AI QUALITY CONSOLE</p><h1>TraceLens</h1><p className="subtitle">Evaluation and observability for reliable AI</p></div></div><div className="topbar-actions"><input className="run-search" value={runSearch} onChange={(event) => setRunSearch(event.target.value)} placeholder="Search runs…" aria-label="Search runs" /><span className={`backend-status ${backendStatus}`}><i />{backendStatus === "checking" ? "Connecting" : backendStatus === "online" ? "API connected" : "API offline"}</span><button className="ghost-button" onClick={() => void checkBackend()} disabled={backendStatus === "checking"}>Check API</button><button className="ghost-button" onClick={() => void copyRunId()} disabled={!selected}>{copiedRunId ? "Copied" : "Copy run ID"}</button><button className="ghost-button" onClick={() => void exportRun()} disabled={!selected}>Export JSON</button><button onClick={() => void loadRuns()} disabled={loadingRuns}>{loadingRuns ? "Loading…" : "Refresh runs"}</button></div></header>
      <div className="workspace">
        <section className="filter-bar panel" aria-label="Dashboard filters"><div><p className="eyebrow">FILTERS</p><strong>Focus the workspace</strong></div><select value={applicationFilter} onChange={(event) => setApplicationFilter(event.target.value)} aria-label="Filter by application"><option value="">All applications</option>{applicationOptions.map((item) => <option key={item}>{item}</option>)}</select><select value={datasetFilter} onChange={(event) => setDatasetFilter(event.target.value)} aria-label="Filter by dataset"><option value="">All datasets</option>{datasetOptions.map((item) => <option key={item}>{item}</option>)}</select><button className="ghost-button" onClick={() => { setApplicationFilter(""); setDatasetFilter(""); setRunSearch(""); }}>Reset</button></section>
        <section className="overview-strip" aria-label="Dashboard summary">
          <article className="overview-card"><span>Applications</span><strong>{applications.length}</strong><small>tracked in the workspace</small></article>
          <article className="overview-card"><span>Datasets</span><strong>{datasets.length}</strong><small>versions evaluated</small></article>
          <article className="overview-card"><span>Total runs</span><strong>{runs.length}</strong><small>latest evaluations</small></article>
          <article className="overview-card"><span>Pass rate</span><strong>{(passRate * 100).toFixed(1)}%</strong><small>across recorded scores</small></article>
        </section>
        <section className="overview-metrics panel" aria-label="Overview metrics">
          <div className="heading"><div><p className="eyebrow">QUALITY OVERVIEW</p><h2>Metric performance</h2></div><span>{overviewMetrics.length} metrics</span></div>
          {overviewMetrics.length === 0 ? <p className="muted">Metrics will appear after the first evaluation run.</p> : <div className="overview-metric-grid">{overviewMetrics.map(([metric, item]) => <article className="overview-metric" key={metric}><div><strong>{metric}</strong><span>{item.total} scores</span></div><b>{(item.value / item.total).toFixed(3)}</b><div className="bar-track"><div className="bar-fill good-fill" style={{ width: `${Math.max(2, (item.value / item.total) * 100)}%` }} /></div><small>{((item.passed / item.total) * 100).toFixed(1)}% passed</small></article>)}</div>}
        </section>
        <QualityTrend runs={filteredRuns} />
        <aside className="panel runs"><div className="heading"><div><p className="eyebrow">RUN HISTORY</p><h2>Evaluation runs</h2></div><span>{visibleRuns.length}</span></div>{error && <p className="error">{error}</p>}{loadingRuns ? <div className="run-loading"><span /><span /><span /></div> : visibleRuns.map((run) => <button key={run.run_id} className={`run ${selected?.run_id === run.run_id ? "active" : ""}`} onClick={() => void selectRun(run)}><strong>{run.application}</strong><small>{run.dataset_id} · {new Date(run.started_at).toLocaleString()}</small></button>)}</aside>
        <section className="panel detail">{selected ? <><p className="eyebrow">TRACE INSPECTION</p><div className="title-row"><div><h2>{selected.application}</h2><p className="muted">{selected.dataset_id} · version {selected.dataset_version}</p></div><span className={selected.scores.every((score) => score.passed) ? "status good" : "status attention"}>{selected.scores.every((score) => score.passed) ? "Healthy" : "Attention needed"}</span></div><div className="metrics"><article><small>Average score</small><b>{average.toFixed(3)}</b></article><article><small>Scores passed</small><b>{selected.scores.filter((score) => score.passed).length}/{selected.scores.length}</b></article><article><small>Traces</small><b>{traces.length}</b></article></div><h3>Compare with baseline</h3><div className="compare-controls"><select value={baselineId} onChange={(event) => setBaselineId(event.target.value)}><option value="">Select baseline run</option>{runs.filter((run) => run.run_id !== selected.run_id).map((run) => <option key={run.run_id} value={run.run_id}>{run.application} · {run.dataset_id} · {new Date(run.started_at).toLocaleDateString()}</option>)}</select><button onClick={() => void compareWithBaseline()} disabled={!baselineId}>Compare</button></div>{comparison.length > 0 && <div className="comparison-table">{comparison.map((item) => <div className="comparison-row" key={item.metric}><span>{item.metric}</span><span>{item.baseline_value.toFixed(3)} → {item.candidate_value.toFixed(3)}</span><strong className={item.passed ? "pass" : "fail"}>{item.delta >= 0 ? "+" : ""}{item.delta.toFixed(3)} {item.passed ? "PASS" : "REGRESSION"}</strong></div>)}</div>}<h3>Metric health</h3><div className="metric-bars">{Object.entries(groupedMetrics).map(([metric, item]) => { const score = item.average / item.total; return <div className="metric-bar" key={metric}><div className="metric-bar-label"><span>{metric}</span><strong className={item.passed === item.total ? "pass" : "fail"}>{score.toFixed(3)}</strong></div><div className="bar-track"><div className={item.passed === item.total ? "bar-fill good-fill" : "bar-fill attention-fill"} style={{ width: `${Math.max(2, score * 100)}%` }} /></div><small>{item.passed}/{item.total} cases passed</small></div>; })}</div><h3>Traces</h3>{traces.map((trace) => <details className="trace" key={trace.case_id}><summary>{trace.case_id} · {trace.question}</summary><p>{trace.response?.answer ?? "No response"}</p><pre>{JSON.stringify(trace.events, null, 2)}</pre></details>)}</> : <div className="empty"><p className="eyebrow">TRACE INSPECTION</p><h2>Select an evaluation run</h2><p className="muted">Choose a run to inspect scores and traces.</p></div>}</section>
      </div>
      {selected && <FeedbackPanel apiUrl={apiUrl} runId={selected.run_id} caseIds={traces.map((trace) => trace.case_id)} />}
    </main>
  );
}
