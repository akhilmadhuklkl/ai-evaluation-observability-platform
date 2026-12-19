from pathlib import Path

import pytest

from app.datasets import DatasetLoadError, load_jsonl_dataset


def write_dataset(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "dataset.jsonl"
    path.write_text(content, encoding="utf-8")
    return path


def test_load_jsonl_dataset_skips_comments_and_blank_lines(tmp_path: Path) -> None:
    path = write_dataset(
        tmp_path,
        '# Evaluation cases\n\n{"case_id":"case-1","question":"Hello"}\n',
    )

    dataset = load_jsonl_dataset(path, dataset_id="smoke", version="1.0")

    assert dataset.dataset_id == "smoke"
    assert dataset.version == "1.0"
    assert len(dataset.cases) == 1
    assert dataset.cases[0].case_id == "case-1"


def test_load_jsonl_dataset_rejects_malformed_json(tmp_path: Path) -> None:
    path = write_dataset(tmp_path, '{"case_id":"case-1"\n')

    with pytest.raises(DatasetLoadError, match="invalid JSON"):
        load_jsonl_dataset(path, dataset_id="bad", version="1")


def test_load_jsonl_dataset_rejects_invalid_case(tmp_path: Path) -> None:
    path = write_dataset(tmp_path, '{"case_id":"case-1"}\n')

    with pytest.raises(DatasetLoadError, match="invalid evaluation case"):
        load_jsonl_dataset(path, dataset_id="bad", version="1")


def test_load_jsonl_dataset_rejects_duplicate_ids(tmp_path: Path) -> None:
    path = write_dataset(
        tmp_path,
        '{"case_id":"same","question":"First"}\n'
        '{"case_id":"same","question":"Second"}\n',
    )

    with pytest.raises(DatasetLoadError, match="duplicate"):
        load_jsonl_dataset(path, dataset_id="duplicate", version="1")


def test_load_jsonl_dataset_rejects_empty_file(tmp_path: Path) -> None:
    path = write_dataset(tmp_path, "# no cases\n\n")

    with pytest.raises(DatasetLoadError, match="no evaluation cases"):
        load_jsonl_dataset(path, dataset_id="empty", version="1")


def test_load_jsonl_dataset_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(DatasetLoadError, match="does not exist"):
        load_jsonl_dataset(tmp_path / "missing.jsonl", dataset_id="missing", version="1")
