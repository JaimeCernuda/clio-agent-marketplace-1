---
name: after-plan-enter
event: tool_result
tool: plan_enter
title: Structure a study plan around competing hypotheses on isolated workflow branches
description: When a root science conversation enters Plan Mode, explain how competing candidate regimes and trust checks map onto compact, individually logged experiments on separate run_workflow branches.
active: true
---
{% if not session.delegated and not tool.is_error %}In a study, a parameter-domain, mechanism, or comparison plan answers the question through **several distinct falsifiable hypotheses** rather than one unlogged multi-hundred-run Cartesian raster: for example, competing candidate bands or boundary mechanisms alongside numerical/perturbation invariance hypotheses (step size, integration horizon, seed or perturbation geometry). Give each hypothesis its own compact, discriminating experiment (a handful of targeted runs, where every individual run is recorded as its own `observation` in `log_entry` with `from_calls` and `measurements` so runtimes stay short and every run is inspectable). Structure the plan's execution around `run_workflow` (`isolate: true`): first open the root `question`, `hypothesis` entries, and `check` entries (`plan_item` / `role: evidence`) in this parent conversation so the study has one root id, then call `run_workflow` (`isolate: true`, one branch step per hypothesis targeting `self` with its hypothesis/check ids, followed by a `merge` step and `editors: ["review"]`) so the hypotheses run concurrently on separate branches and stream live into `query_log`.{% endif %}
