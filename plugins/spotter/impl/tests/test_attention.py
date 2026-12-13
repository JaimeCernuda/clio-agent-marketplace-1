"""Real SafeTensors reads with synthetic, explicitly known attention values."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from clio_schemas.attention import DECAYED_MAX, UNIFORM_MEAN
from safetensors.numpy import save_file

from spotter_ai.attention import AttentionEvidence


class Query:
    """Test-only store holding one descriptor and recording filters."""

    def __init__(self, rows: list[dict[str, Any]]) -> None:
        self.rows = rows
        self.queries: list[dict[str, Any]] = []

    def query_attention_tasks(self, match: dict[str, Any], limit: int) -> list[dict[str, Any]]:
        self.queries.append(match)
        return self.rows[:limit]


@pytest.fixture
def capture(tmp_path: Path) -> tuple[dict[str, Any], Path]:
    """Write a real file; expected weights and mass are calculable by hand."""
    root = tmp_path / "attention"
    path = root / "workflow" / "chatcmpl-test-abcd_g0.safetensors"
    path.parent.mkdir(parents=True)
    save_file(
        {
            "prompt_token_ids": np.array([10, 20, 30, 40], dtype=np.int64),
            "segments": np.array([[0, 2, 1], [2, 4, 1]], dtype=np.int64),
            "topk_pos": np.array([[0, 2], [0, 2]], dtype=np.int64),
            "val_all_avg": np.array([[0.2, 0.3], [0.4, 0.1]], dtype=np.float64),
            "val_all_max": np.array([[0.6, 0.7], [0.8, 0.5]], dtype=np.float64),
            "topk_residual": np.array([[0.5], [0.5]], dtype=np.float64),
        },
        str(path),
        metadata={"request_id": "chatcmpl-test-abcd"},
    )
    record = {
        "task_id": "chatcmpl-test-abcd:g0",
        "activity_id": "decode_attention",
        "used": {
            "request_id": "chatcmpl-test-abcd",
            "num_prompt_tokens": 4,
            "num_decode_tokens": 2,
        },
        "attention_stats": {
            "format": "safetensors",
            "uri": path.as_uri(),
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        },
    }
    return record, root


def test_mass_stays_uniform_while_heat_uses_shared_profile(
    capture: tuple[dict[str, Any], Path],
) -> None:
    """Duplicate selections count once and profile changes preserve total mass."""
    record, root = capture
    reader = AttentionEvidence(Query([record]), root)
    mean = reader.inspect("chatcmpl-test", [1, 0, 1], UNIFORM_MEAN)
    decay = reader.inspect("chatcmpl-test", [1, 0], DECAYED_MAX)
    assert mean["steps"] == [0, 1]
    assert mean["sources"][0]["score"] == pytest.approx(0.3)
    assert decay["sources"][0]["score"] == pytest.approx(2 / 3 * 0.6 + 1 / 3 * 0.8)
    assert [s["mass"] for s in mean["sources"]] == pytest.approx([0.3, 0.2])
    assert [s["mass"] for s in decay["sources"]] == pytest.approx([0.3, 0.2])
    assert decay["residual_mass"] == mean["residual_mass"] == 0.5
    assert mean["profile_revision"] != decay["profile_revision"]
    assert mean["sources"][0]["retained_tokens"] == 1
    assert len(mean["top_tokens"]) == 2
