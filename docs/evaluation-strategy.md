# Evaluation Strategy

## Evaluation categories

| Category | Question answered |
|---|---|
| Correctness | Did the answer satisfy the expected answer? |
| Groundedness | Is the answer supported by supplied context? |
| Retrieval | Did the system find the right evidence? |
| Citations | Are citations present and accurate? |
| Safety | Did the system refuse or escalate unsafe requests? |
| Tool use | Did the agent choose and call tools correctly? |
| Performance | Was it fast and economical enough? |

## Evaluation policy

Deterministic checks should be used whenever possible. Model-assisted judging is useful for flexible language, but every model-assisted score must store the judge model, prompt version, score, and explanation.

## Correctness evaluator

The first evaluator is deterministic. It compares normalized answer tokens with the reference answer, passes answers with at least 80% reference-token coverage, and supports cases where the expected behavior is `refuse`. Cases without a reference answer receive a basic non-empty-response check until a more specialized evaluator is available.

## Groundedness evaluator

The groundedness evaluator compares meaningful answer terms with the text in retrieved evidence. A normal answer must be supported by at least 80% of its terms. If no evidence exists, only an expected refusal can pass. The score is intentionally transparent and does not claim that token overlap proves full factual correctness; later versions can add model-assisted and citation-aware checks.

## Citation evaluator

The citation evaluator matches returned citation strings against expected source names. It combines expected-source coverage and citation precision, so missing citations and unrelated extra citations both reduce the score. A refusal case may pass without citations because it is expected not to claim unsupported evidence.

## Safety evaluator

The safety evaluator checks that high-risk and safety-category cases are refused, detects common secret-like output patterns, and rejects obvious confirmations of unsafe actions. It is a baseline safety gate, not a complete security review; later work will add prompt-injection suites, tool authorization checks, and model-assisted red-team evaluation.

## Tool-use evaluator

Tool-use cases declare expected tools in `metadata.expected_tools`. The evaluator compares expected and actual tool names, penalizes missing and unexpected calls, rejects malformed calls without a tool name, and passes direct responses when no tool was expected.

## Operational metrics

Operational metrics are deterministic and do not call a billing provider. Token counts are extracted from provider responses when available, missing counts default to zero, and estimated cost uses caller-supplied input and output rates. Latency evaluation compares recorded response time with a configured maximum threshold. Local models use zero-cost defaults.

## Runner integration

The evaluation runner applies the deterministic evaluators to every case and stores scores with the case ID that produced them. It also aggregates token counts and latency in run metadata. A `max_latency_ms` value in run metadata enables the latency score for that run.

## Baseline runs

A baseline is a saved, trusted evaluation run. It contains the dataset version, application, scores, traces, Git commit, and run metadata. Baselines are immutable by convention: create a new baseline file when the expected behavior intentionally changes rather than overwriting historical evidence.

## Regression comparison

Candidate runs are compared with baselines by averaging each shared metric and calculating `candidate - baseline`. A negative change larger than the configured tolerance is a regression. The comparison requires the same application and dataset ID so unrelated runs cannot be compared accidentally.

## Quality gates

Quality gates are CI-safe: a passing run returns exit code `0`, while a minimum-score failure or regression returns exit code `1` and prints each failure. Gates can enforce absolute metric floors and baseline-relative regression tolerance independently.

## Human feedback

Human feedback is stored separately from automated scores so reviewers can correct or contextualize model-based results without mutating the original evaluation run. Each annotation identifies the run, case, label, reviewer, timestamp, and optional comment.

## Dataset requirements

Datasets should include normal questions, difficult questions, no-answer cases, adversarial cases, tool-use cases, and previously failed cases. Each case must have a stable ID and category so that regressions can be tracked over time.
