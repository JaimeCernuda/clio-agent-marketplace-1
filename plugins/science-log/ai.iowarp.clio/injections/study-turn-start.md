---
name: study-turn-start
event: turn_start
title: Keep the science log and study skills in view on a root science turn
description: At the start of a root turn on a science agent, describe how the Science log tab, planning and run-a-study work together on empirical questions.
active: true
---
{% if not session.delegated %}The Science log tab is where the person follows an empirical study and verifies its claims against recorded calls. `log_entry`'s schema covers only individual entry fields, while `run-a-study`, `experimental-design`, and `planning` hold how a study is framed, checked, and branched (`list_studies` shows prior workspace studies, and `query_log` holds the live hypotheses, runs, and results whenever the person asks where a study stands).{% if not plan.exists %} An open simulation or parameter-regime study has unfixed conventions (equations, scaling, boundary and seed conditions), competing candidate regions or mechanisms, and separate trust experiments: starting an ad-hoc sweep first commits compute to unreviewed assumptions and leaves checks undeclared, whereas entering Plan Mode (`plan_enter`, `plan_update`, `plan_exit`) after reading those skills pauses only for in-place approval and immediately resumes execution so the competing hypotheses run on separate isolated branches (`run_workflow` with `isolate: true`).{% endif %}{% endif %}
