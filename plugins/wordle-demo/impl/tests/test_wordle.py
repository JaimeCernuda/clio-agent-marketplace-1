"""wordle-demo end to end: a game through the server is strict and never names its answer."""

from __future__ import annotations

import json

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from wordle_demo.game import Bench
from wordle_demo.server import CALLER_META_KEY, UI_EVENT_META_KEY, create_server

SECRET = "test-secret-not-the-real-one"


async def test_guesses_are_strict_and_each_carries_its_board_event() -> None:
    server = create_server(SECRET)
    async with Client(server) as client:
        meta = {CALLER_META_KEY: {"session": "sess_branch", "root": "sess_root"}}
        call = await client.call_tool("new_game", {"seed": 3}, meta=meta)
        started = call.data
        game_id = started["game_id"]
        opened = call.meta[UI_EVENT_META_KEY]
        assert started["status"] == "playing" and opened["group"] == "sess_branch"
        assert opened["view"] == "board" and opened["rows"] == []
        assert set(opened) == {"view", "key", "group", "rows"}  # records only, no chart
        assert "ui_event" not in json.dumps(started)  # the model never sees the event
        listed = (await client.call_tool("word_list", {})).data["words"]
        with pytest.raises(ToolError, match="wrong_length"):
            await client.call_tool("guess", {"game_id": game_id, "word": "abc"})
        with pytest.raises(ToolError, match="not_in_list"):
            await client.call_tool("guess", {"game_id": game_id, "word": "zzzzz"})
        state = (await client.call_tool("game_state", {"game_id": game_id})).data
        assert state["turns_used"] == 0  # rejected guesses cost no turn
        call = await client.call_tool("guess", {"game_id": game_id, "word": listed[0]})
        result = call.data
        assert len(result["feedback"]) == 5 and result["turns_left"] == 5
        event = call.meta[UI_EVENT_META_KEY]
        assert event["key"] == game_id
        assert "".join(row["letter"] for row in event["rows"]).lower() == listed[0]
        assert [row["state"] for row in event["rows"]] == result["feedback"]
        # No result names the answer.
        answer = server_answer(server, game_id)
        for word in listed[1:6]:
            if word != answer:
                text = json.dumps(
                    (await client.call_tool("guess", {"game_id": game_id, "word": word})).data
                )
                assert answer not in text or answer == word


def server_answer(_server: object, game_id: str) -> str:
    """The answer, read from the bench object only to check results never carry it."""

    return _BENCHES[-1].game(game_id).answer


_BENCHES: list[Bench] = []
_original_init = Bench.__init__


def _tracking_init(self: Bench, *args: object, **kwargs: object) -> None:
    _original_init(self, *args, **kwargs)  # type: ignore[arg-type]
    _BENCHES.append(self)


Bench.__init__ = _tracking_init  # type: ignore[method-assign]
