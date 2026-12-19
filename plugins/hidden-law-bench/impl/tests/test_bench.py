"""hidden-law-bench end to end: strict measurements kept per study through the server."""

from __future__ import annotations

import json

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from hidden_law_bench.law import INPUTS
from hidden_law_bench.server import CALLER_META_KEY, UI_EVENT_META_KEY, create_server

SECRET = "test-secret-not-the-real-one"
MID = {name: (low + high) / 2 for name, (_u, low, high, _r) in INPUTS.items()}


async def test_measurements_are_strict_kept_per_study_and_carry_their_event() -> None:
    server = create_server(SECRET)
    one = {CALLER_META_KEY: {"session": "sess_a", "root": "sess_study1"}}
    two = {CALLER_META_KEY: {"session": "sess_b", "root": "sess_study2"}}
    async with Client(server) as client:
        described = (await client.call_tool("apparatus", {})).data
        assert set(described["inputs"]) == set(INPUTS) and described["noise"]
        for bad, reason in (
            ({**MID, "arm_length_m": 9.0}, "out_of_range"),
            ({"arm_length_m": 1.0}, "settings_invalid"),
            ({**MID, "colour": 1}, "settings_invalid"),
        ):
            with pytest.raises(ToolError, match=reason):
                await client.call_tool("measure", {"settings": bad}, meta=one)
        first = await client.call_tool("measure", {"settings": MID, "repeats": 3}, meta=one)
        readings = first.data["readings"]
        assert len(readings) == 3 and len({r["ten_cycles_s"] for r in readings}) == 3
        event = first.meta[UI_EVENT_META_KEY]
        assert event["view"] == "readings" and event["group"] == "sess_a"
        assert set(event) == {"view", "key", "group", "rows"}  # records only, no chart
        assert len(event["rows"]) == 3 and "branch" not in json.dumps(first.data)
        await client.call_tool("measure", {"settings": MID}, meta=one)
        await client.call_tool("measure", {"settings": MID}, meta=two)
        history = (await client.call_tool("history", {}, meta=one)).data
        assert history["count"] == 4 and list(history["branches"]) == ["sess_a"]
