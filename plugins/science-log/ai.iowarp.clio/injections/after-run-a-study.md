---
name: after-run-a-study
event: tool_result
tool: load_skill
title: Frame open simulation and multi-hypothesis studies in Plan Mode before opening the log
description: When run-a-study is loaded on a root session with no plan yet, explain how Plan Mode and isolated workflow branches fit open simulation and parameter-search studies.
active: true
---
{% if not session.delegated and not plan.exists and not tool.is_error and "run-a-study" in (tool.args.skill_id or "") %}A single check or calibration on an already-configured apparatus has fixed equations and opens its study directly; an open simulation or parameter-regime study has unfixed conventions (equations, scaling, boundary and seed conditions, classifier definition), competing candidate regions or mechanisms, and separate trust experiments (`convergence`, `invariant`, `held_out`, seed sensitivity) whose `check` criteria have no approved `basis` until planned. Loading `planning` and `experimental-design` and handing back a concise plan in Plan Mode (`plan_enter`, `plan_update`, `plan_exit`) settles those choices, hypotheses, and acceptance checks for approval before any simulation runs, after which `run_workflow` (`isolate: true`) tests each hypothesis on its own branch.{% endif %}
