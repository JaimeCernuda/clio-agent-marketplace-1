---
name: study-turn-start
event: turn_start
title: Keep the science log and study skills in view on a root science turn
description: At the start of a root turn on a science agent, describe how the Science log tab, planning and run-a-study work together on empirical questions.
active: true
---
{% if not session.delegated %}The Science log tab is where the person follows an empirical study and verifies its claims against recorded calls. For a direct single-apparatus measurement, loading `run-a-study` alongside `list_studies` before opening the study puts `objective` vs `evidence` checks, pre-run declaration, `outcome` verdicts, `arises_from` revisions, and `builds_on` links in view. When a question spans an open parameter space or simulation with competing candidate regimes and trust bounds to design, loading `planning`, `run-a-study`, and `experimental-design` before `plan_enter` lets the plan set out several competing hypotheses and their experiments so that after approval each hypothesis runs on its own isolated branch (`run_workflow` with `isolate: true`). When answering where an open study stands, `query_log` gives the exact hypotheses, runs, and findings currently recorded in the log.{% endif %}
