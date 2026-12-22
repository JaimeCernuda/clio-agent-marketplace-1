"""D3: every plugin A2UI catalog loads in clio-agent, still fits the kernels the renderer
draws, and the examples it teaches the model are messages the agent accepts."""

from __future__ import annotations

import json
import re
import sys
from importlib.resources import files
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from kernel_fit import drift

ROOT = Path(__file__).resolve().parents[2]
CATALOGS = sorted(
    p.parent for p in ROOT.glob("plugins/*/ai.iowarp.clio/a2ui/*/catalog.json")
)
FENCE = re.compile(r"[ \t]*```json[ \t]*\n(.*?)\n[ \t]*```", re.DOTALL)
MESSAGES = {"createSurface", "updateComponents", "updateDataModel", "deleteSurface"}
CHART_SPECS = sorted(ROOT.glob("plugins/*/skills/*/*.vl.json"))

def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _kernels() -> list[dict[str, Any]]:
    schemas = files("clio_schemas") / "schemas" / "a2ui"
    return [
        json.loads((schemas / "v0_9_1/catalogs/basic/catalog.json").read_text("utf-8")),
        json.loads(
            (schemas / "catalogs/clio-workspace/v1/catalog.json").read_text("utf-8")
        ),
    ]


def _sidecar(directory: Path) -> Any:
    from clio_schemas.a2ui.sidecar import CatalogSidecar

    return CatalogSidecar.model_validate_json(
        (directory / "catalog.clio.json").read_text("utf-8")
    )


@pytest.mark.parametrize("directory", CATALOGS, ids=lambda p: p.name)
def test_catalog_loads_in_clio_agent(directory: Path) -> None:
    from clio_agent.gact.a2ui_catalogs.plugin import load_catalog_directory

    entry, errors = load_catalog_directory(directory, directory.name)
    assert not errors, errors
    assert entry is not None


@pytest.mark.parametrize("directory", CATALOGS, ids=lambda p: p.name)
def test_catalog_components_fit_the_kernels_they_implement(directory: Path) -> None:
    sidecar = _json(directory / "catalog.clio.json")
    gaps = set(drift(_json(directory / "catalog.json"), sidecar, _kernels()))
    assert gaps == set(), sorted(gaps)


@pytest.mark.parametrize("directory", CATALOGS, ids=lambda p: p.name)
def test_instruction_examples_are_messages_the_agent_accepts(directory: Path) -> None:
    import jsonschema
    from clio_schemas.a2ui.sidecar import render_narration
    from clio_schemas.a2ui.validation import catalog_validators, message_validator

    sidecar = _sidecar(directory)
    catalog = _json(directory / "catalog.json")
    messages = message_validator("server_to_client", catalog=catalog)
    components = catalog_validators(catalog)
    events = {
        frozenset((route.context_schema or {}).get("properties", {})): route
        for route in sidecar.events.values()
        if route.context_schema
    }
    text = (directory / sidecar.instructions).read_text(encoding="utf-8")
    for block in FENCE.findall(text):
        example = json.loads(block)
        if not isinstance(example, dict):
            continue
        if MESSAGES & set(example):
            messages.validate(example)
            for comp in (example.get("updateComponents") or {}).get("components", []):
                components[comp["component"]].validate(comp)
        elif frozenset(example) in events:
            route = events[frozenset(example)]
            jsonschema.validate(example, route.context_schema)
            if route.narration:
                assert render_narration(route, example), example


@pytest.mark.parametrize("path", CHART_SPECS, ids=lambda p: p.parent.name)
def test_shipped_chart_specs_pass_the_chart_guard(path: Path) -> None:
    from clio_schemas.a2ui.chart_spec import check_chart_spec

    assert check_chart_spec(_json(path)) == []
