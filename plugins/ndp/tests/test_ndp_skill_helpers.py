"""Run bundled NDP helpers on variable selections and actual text/event framing."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "work-with-ndp"


def _module(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, SKILL / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def prepare() -> ModuleType:
    return _module("prepare_dataset")


@pytest.fixture(scope="module")
def inspect() -> ModuleType:
    return _module("inspect_capture")


def _receipt(index: int = 0) -> dict[str, Any]:
    digest = hashlib.sha256(f"result {index}".encode()).hexdigest()
    return {
        "id": f"receipt-{index}",
        "artifact_id": f"artifact-version-{index}",
        "endpoint_id": "selected-endpoint",
        "state": "verified",
        "sha256": digest,
        "size": 8,
        "bucket": "research",
        "key": f"project/{digest}/result {index}.csv",
        "resource": {
            "name": f"result {index}.csv",
            "format": "CSV",
            "size": 8,
            "url": f"s3://research/project/{digest}/result%20{index}.csv",
        },
    }


@pytest.mark.parametrize("count", [1, 2, 3, 7])
def test_requested_selection_sizes_preserve_names_and_version_provenance(
    prepare: ModuleType, count: int
) -> None:
    result = prepare.prepare_dataset(
        name="estuary-results",
        title="Estuary results",
        organization="org-id",
        receipts=[_receipt(index) for index in range(count)],
        resources=[],
    )
    assert len(result["dataset"]["resources"]) == count
    assert result["dataset"]["owner_org"] == "org-id" and result["dataset"]["private"]
    assert [row["name"] for row in result["dataset"]["resources"]] == [
        f"result {index}.csv" for index in range(count)
    ]
    assert [row["artifact_id"] for row in result["evidence"]["uploads"]] == [
        f"artifact-version-{index}" for index in range(count)
    ]


def test_sse_fixture_distinguishes_event_id_cursor_and_replay_timestamps(
    inspect: ModuleType,
) -> None:
    result = inspect.inspect_capture(SKILL / "examples/replay-segment.sse")
    assert result["complete_events"] == 4 and not result["incomplete_event"]
    assert result["events_by_type"] == {"hello": 1, "sample": 2, "done": 1}
    assert result["last_event_id"] == "43" and result["resume_cursor"] == "row:44"
    assert "2020-01-01" in result["sample_events"][1]["data"]


def test_cli_showcases_run_without_writing_inputs(tmp_path: Path) -> None:
    before = (SKILL / "examples/hosted-resources.json").read_bytes()
    prepared = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts/prepare_dataset.py"),
            "--name",
            "coastal-data",
            "--title",
            "Coastal data",
            "--organization",
            "coastal-lab",
            "--resources",
            str(SKILL / "examples/hosted-resources.json"),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=20,
    )
    assert len(json.loads(prepared.stdout)["dataset"]["resources"]) == 2
    assert (SKILL / "examples/hosted-resources.json").read_bytes() == before
    bad_receipt = tmp_path / "unverified.json"
    bad_receipt.write_text('{"state":"unverified"}', encoding="utf-8")
    failed = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts/prepare_dataset.py"),
            "--name",
            "coastal-data",
            "--title",
            "Coastal data",
            "--organization",
            "coastal-lab",
            "--receipt",
            str(bad_receipt),
        ],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert failed.returncode == 2 and not failed.stdout and "verified" in failed.stderr
    sample = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts/inspect_capture.py"),
            str(SKILL / "examples/replay-segment.sse"),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert json.loads(sample.stdout)["resume_cursor"] == "row:44"
