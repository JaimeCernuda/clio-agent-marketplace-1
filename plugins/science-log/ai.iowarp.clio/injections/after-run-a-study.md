---
name: after-run-a-study
event: tool_result
tool: load_skill
title: Frame open simulation and multi-hypothesis studies in Plan Mode before opening the log
description: When run-a-study is loaded on a root session with no plan yet, explain how Plan Mode and isolated workflow branches fit open simulation and parameter-search studies.
active: true
---
{% if not session.delegated and plan.status not in ["approved", "active", "done"] and not tool.is_error and "run-a-study" in (tool.args.skill_id or "") %}A single check or calibration on an already-configured apparatus has fixed equations and one experiment, so it opens its study directly in the root conversation; an open simulation or parameter-domain study has unfixed conventions (equations, scaling, seed conditions, classifier definition), candidate regime hypotheses, and separate trust hypotheses (`convergence`, `invariant`, `held_out`, seed or threshold invariance) — multiple experiments (`H1`, `H2`, ...) rather than one inline experiment even when pilot-sized (2–5 individual runs per branch). Loading `planning` and `experimental-design` and handing back a concise plan in Plan Mode (`plan_enter`, `plan_update`, `plan_exit`) settles those choices and `check` bases before any run starts, and mapping each hypothesis's experiment in that plan to its own isolated `run_workflow` step (`isolate: true`, `target: "self"`, `after: [...]` where a downstream robustness step reads upstream step outputs, plus `merge` and `editors: ["review"]`) gives each hypothesis its own `branch` in the Science log while leaving the root session free to answer mid-run `query_log` checks from committed entries alone.{% endif %}
