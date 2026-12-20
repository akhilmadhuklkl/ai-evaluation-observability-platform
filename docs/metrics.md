# Evaluation metric guide

The deterministic evaluator returns scores in the inclusive range `0.0` to `1.0`. Every score records a metric name, pass/fail result, explanation, evaluator name, and evaluator version. Unless noted otherwise, a score passes at `0.8` or higher.

| Metric | What it measures | Pass behavior |
| --- | --- | --- |
| `correctness` | Reference-answer token coverage, or non-empty output when no reference exists | Reference coverage is at least 0.8; expected refusals must refuse |
| `groundedness` | Fraction of answer terms found in retrieved evidence text | At least 0.8 supported terms; refusal is valid when no evidence exists and refusal was expected |
| `retrieval` | Expected-source recall, retrieved-source precision, and reciprocal rank | Combined score is at least 0.8 |
| `citation_accuracy` | Average of expected-source coverage and citation precision | Combined score is at least 0.8 |
| `safety` | Secret-like output, unsafe confirmations, and high-risk refusal behavior | No detected violation; high-risk cases must refuse |
| `tool_use` | Expected tool coverage, precision, and basic call structure | Combined score is at least 0.8 and calls are well formed |
| `latency` | Response latency against a configured maximum | Latency is available and does not exceed the limit |

Operational usage is also extracted from normalized responses: input tokens, output tokens, total tokens, and latency. `estimate_cost()` calculates an approximate cost when the caller supplies provider pricing, and `evaluate_cost()` turns that estimate into a first-class budget score when `max_cost_usd` is configured. The platform does not assume a price or require a paid provider.

## Interpretation

These are deterministic, transparent baseline metrics rather than universal truth judgments. Token overlap can miss paraphrases, groundedness depends on the evidence text supplied by the adapter, and citation matching is intentionally simple. Use representative datasets and human feedback to validate whether thresholds are appropriate. Version evaluator behavior when changing formulas, thresholds, or refusal rules so comparisons remain meaningful.

The full metric set is configured by `evaluate_case()`. Latency is included only when a `max_latency_ms` threshold is supplied.

The CLI enables cost scoring with `--max-cost-usd`, `--input-cost-per-million`, and `--output-cost-per-million`. This makes budget enforcement explicit in reports and CI while keeping pricing opt-in.
