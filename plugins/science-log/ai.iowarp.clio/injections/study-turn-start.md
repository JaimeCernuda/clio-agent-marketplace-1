---
name: study-turn-start
event: turn_start
title: Keep the science log and study skills in view on a root science turn
description: At the start of a root turn on a science agent, describe how the Science log tab, planning and run-a-study work together on empirical questions.
active: true
---
{% if not session.delegated %}The Science log tab is where the person follows an empirical study — even a quick bench or single-run question — and checks its claims against the recorded calls. A small study needs no workflow, only `log_entry` in this conversation; `run-a-study` (with `planning` and `experimental-design` when designing a study) describes how scouting apparatus range or prior studies (`list_studies`, `query_log`) comes first, and how logging the study's question, hypothesis, `objective` and `evidence` checks, and experiment before the first measurement run keeps `declared_after_run` false so checks stand as independent verification.{% endif %}
