"""Evaluation execution services."""

from .baseline import BaselineLoadError, load_baseline, save_baseline
from .gates import QualityGateResult, check_minimum_scores, check_regressions
from .judge import DeterministicJudge, LLMJudge, LLMJudgeError
from .ollama import OllamaJudgeProvider, OllamaProviderError
from .regression import compare_runs
from .runner import EvaluationRunner, EvaluationRunnerError
from .scoring import evaluate_case

__all__ = [
    "BaselineLoadError",
    "compare_runs",
    "EvaluationRunner",
    "EvaluationRunnerError",
    "evaluate_case",
    "QualityGateResult",
    "check_minimum_scores",
    "check_regressions",
    "DeterministicJudge",
    "LLMJudge",
    "LLMJudgeError",
    "OllamaJudgeProvider",
    "OllamaProviderError",
    "load_baseline",
    "save_baseline",
]
