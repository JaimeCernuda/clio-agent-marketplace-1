---
name: after-plan-enter
event: tool_result
tool: plan_enter
title: Structure a study plan around competing hypotheses on isolated workflow branches
description: When a root science conversation enters Plan Mode, explain how competing candidate regimes and trust checks map onto compact, individually logged experiments on separate run_workflow branches.
active: true
---
{% if not session.delegated and not tool.is_error %}In a study, a parameter-domain, mechanism, or comparison plan rests on distinct falsifiable hypotheses — competing candidate bands or boundary mechanisms alongside numerical and perturbation invariance hypotheses (step size, integration horizon, seed or perturbation geometry) — rather than a single unlogged grid raster. Compact discriminating experiments (a handful of targeted runs per hypothesis, each recorded as its own `observation` in `log_entry` with `from_calls` and `measurements`) keep runtimes to seconds or minutes and leave every run inspectable in the log. Opening the root `question`, `hypothesis` entries, and `check` entries (`plan_item` / `role: evidence`) in the parent conversation gives the study one root id before `run_workflow` (`isolate: true`, one branch step per hypothesis targeting `self` with its hypothesis and check ids, followed by a `merge` step and `editors: ["review"]`) runs the branches side by side and streams their entries into `query_log`.{% endif %}
