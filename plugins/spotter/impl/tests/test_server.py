"""FastMCP contract tests for the provider-aware Spotter surface."""

import json
from pathlib import Path

import pytest
from fastmcp import Client

from spotter_ai.config import NativeQueryConfig
from spotter_ai.providers.jsonl import JsonlProvider
from spotter_ai.server import WATCHER_TOOLS, create_server
from spotter_ai.service import ProvenanceService


def _native_provider(tmp_path: Path) -> JsonlProvider:
    """One real native provider over a single correlated model-call event."""
    journal = tmp_path / "events.jsonl"
    journal.write_text(
        json.dumps(
            {
                "event_type": "lm.completed",
                "event_id": "event-1",
                "session_id": "session-1",
                "trace_id": "campaign-1",
                "turn_id": "turn-1",
                "occurred_at": "2026-08-22T12:00:00Z",
                "actor": {"agent_id": "agent-1"},
                "payload": {"correlation_id": "correlation-1"},
            }
        )
        + "\n",
        encoding="utf-8",
    )
    return JsonlProvider(NativeQueryConfig(journal, tmp_path))


@pytest.fixture
def native_server(tmp_path: Path):
    """Create a server backed by one real native provider."""
    provider = _native_provider(tmp_path)
    return create_server(service=ProvenanceService(provider, provider))


async def test_cross_domain_correlation_uses_same_native_evidence_once(native_server) -> None:
    """Correlation keeps the two domain labels even when one store serves both."""
    async with Client(native_server) as client:
        served = {tool.name for tool in await client.list_tools()}
        result = await client.call_tool("trace_correlation", {"correlation_id": "correlation-1"})

    assert served == WATCHER_TOOLS
    assert result.data["agentic"]["count"] == 1
    assert result.data["artifact"]["count"] == 1
    assert result.data["agentic"]["items"] == result.data["artifact"]["items"]
