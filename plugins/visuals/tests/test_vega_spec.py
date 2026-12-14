"""End-to-end test for the Altair spec pre-check bundled with present-interactive-analysis."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

_SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "present-interactive-analysis"
    / "scripts"
    / "vega_spec.py"
)


def _check(spec_file: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(_SCRIPT), "check", str(spec_file)],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )


def test_check_cli_accepts_a_named_source_spec_and_refuses_an_altair_dataframe_export(
    tmp_path: Path,
) -> None:
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"name": "source"},
        "params": [{"name": "sel", "select": {"type": "point", "fields": ["entity"]}}],
        "mark": "line",
        "encoding": {
            "x": {"field": "t", "type": "temporal"},
            "y": {"field": "value", "type": "quantitative"},
            "color": {"field": "entity", "type": "nominal"},
        },
    }
    good = tmp_path / "good.json"
    good.write_text(json.dumps(spec), encoding="utf-8")
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps(
            {**spec, "data": {"name": "data-1"}, "datasets": {"data-1": [{"t": 1}]}}
        ),
        encoding="utf-8",
    )

    passed = _check(good)
    assert passed.returncode == 0, passed.stdout + passed.stderr
    assert "OK" in passed.stdout

    refused = _check(bad)
    assert refused.returncode == 1, refused.stdout + refused.stderr
    assert "problem(s)" in refused.stdout
    assert "datasets" in refused.stdout
