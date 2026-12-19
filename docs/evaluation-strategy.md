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

## Dataset requirements

Datasets should include normal questions, difficult questions, no-answer cases, adversarial cases, tool-use cases, and previously failed cases. Each case must have a stable ID and category so that regressions can be tracked over time.
