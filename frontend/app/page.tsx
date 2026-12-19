"use client";

import { useEffect, useState } from "react";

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

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function Dashboard() {
  const [runs, setRuns] = useState<Run[]>([]);
  const [selected, setSelected] = useState<Run | null>(null);
  const [traces, setTraces] = useState<Trace[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function loadRuns() {
    try {
      const response = await fetch(`${apiUrl}/api/runs?limit=100`);
      if (!response.ok) throw new Error(`API request failed (${response.status})`);
      setRuns(await response.json());
      setError(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to load runs");
    }
  }

  async function selectRun(run: Run) {
    setSelected(run);
    const response = await fetch(`${apiUrl}/api/runs/${run.run_id}/traces`);
    if (response.ok) setTraces(await response.json());
  }

  // The initial fetch synchronizes the client dashboard with the backend API.
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { void loadRuns(); }, []);

  const average = selected?.scores.length
    ? selected.scores.reduce((sum, score) => sum + score.value, 0) / selected.scores.length
    : 0;

  return (
    <main className="shell">
      <header className="topbar"><div><p className="eyebrow">PROJECT 14</p><h1>AI Evaluation Observatory</h1></div><button onClick={() => void loadRuns()}>Refresh runs</button></header>
      <div className="workspace">
        <aside className="panel runs"><div className="heading"><div><p className="eyebrow">RUN HISTORY</p><h2>Evaluation runs</h2></div><span>{runs.length}</span></div>{error && <p className="error">{error}</p>}{runs.map((run) => <button key={run.run_id} className={`run ${selected?.run_id === run.run_id ? "active" : ""}`} onClick={() => void selectRun(run)}><strong>{run.application}</strong><small>{run.dataset_id} · {new Date(run.started_at).toLocaleString()}</small></button>)}</aside>
        <section className="panel detail">{selected ? <><p className="eyebrow">TRACE INSPECTION</p><h2>{selected.application}</h2><p className="muted">{selected.dataset_id} · version {selected.dataset_version}</p><div className="metrics"><article><small>Average score</small><b>{average.toFixed(3)}</b></article><article><small>Scores passed</small><b>{selected.scores.filter((score) => score.passed).length}/{selected.scores.length}</b></article><article><small>Traces</small><b>{traces.length}</b></article></div><h3>Traces</h3>{traces.map((trace) => <details className="trace" key={trace.case_id}><summary>{trace.case_id} · {trace.question}</summary><p>{trace.response?.answer ?? "No response"}</p><pre>{JSON.stringify(trace.events, null, 2)}</pre></details>)}</> : <div className="empty"><p className="eyebrow">TRACE INSPECTION</p><h2>Select an evaluation run</h2><p className="muted">Choose a run to inspect scores and traces.</p></div>}</section>
      </div>
    </main>
  );
}
