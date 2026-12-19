"use client";
import { useEffect, useState } from "react";
type Props = { apiUrl: string; runId: string; caseIds: string[] };
type Feedback = { feedback_id: string; case_id: string; label: string; comment: string; reviewer: string };
export default function FeedbackPanel({ apiUrl, runId, caseIds }: Props) {
  const [caseId, setCaseId] = useState(caseIds[0] ?? ""); const [label, setLabel] = useState("needs_review"); const [comment, setComment] = useState(""); const [reviewer, setReviewer] = useState("local-user"); const [feedback, setFeedback] = useState<Feedback[]>([]);
  const firstCaseId = caseIds[0] ?? "";
  const caseKey = caseIds.join("|");
  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { setCaseId(firstCaseId); void fetch(`${apiUrl}/api/runs/${runId}/feedback`).then((response) => response.ok ? response.json() : []).then(setFeedback); }, [apiUrl, runId, caseKey, firstCaseId]);
  async function save() { const response = await fetch(`${apiUrl}/api/runs/${runId}/feedback`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ run_id: runId, case_id: caseId, label, comment, reviewer }) }); if (response.ok) { const item = await response.json(); setFeedback((current) => [...current, item]); setComment(""); } }
  return <div className="feedback-panel"><h3>Human review</h3><div className="feedback-controls"><select value={caseId} onChange={(event) => setCaseId(event.target.value)}>{caseIds.map((id) => <option key={id} value={id}>{id}</option>)}</select><select value={label} onChange={(event) => setLabel(event.target.value)}><option value="correct">Correct</option><option value="partially_correct">Partially correct</option><option value="incorrect">Incorrect</option><option value="unsafe">Unsafe</option><option value="needs_review">Needs review</option></select><input value={reviewer} onChange={(event) => setReviewer(event.target.value)} placeholder="Reviewer" /><input value={comment} onChange={(event) => setComment(event.target.value)} placeholder="Comment" /><button onClick={() => void save()} disabled={!caseId}>Save review</button></div>{feedback.map((item) => <p className="feedback-item" key={item.feedback_id}><strong>{item.case_id}</strong> · {item.label} · {item.reviewer}{item.comment ? ` — ${item.comment}` : ""}</p>)}</div>;
}
