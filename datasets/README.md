# Synthetic evaluation datasets

`synthetic_comprehensive.jsonl` is the local, non-sensitive smoke dataset for the full evaluation matrix. It includes normal, difficult, no-answer, citation, safety, tool-calling, and prompt-injection cases. It is safe to use in tests and does not contain private customer data.

Load it with:

```powershell
python scripts/run_evaluation.py `
  --adapter fake `
  --dataset datasets/synthetic_comprehensive.jsonl `
  --dataset-id synthetic-comprehensive `
  --version 1.0 `
  --output reports/synthetic-comprehensive.json
```
