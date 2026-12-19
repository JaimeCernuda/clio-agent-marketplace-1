---
name: after-plan-enter
event: tool_result
tool: plan_enter
title: Independent branches and per-run observations in multi-hypothesis study plans
description: When a root science conversation enters Plan Mode, explain why multi-hypothesis studies use separate run_workflow branches and per-run observations even on a fast shared simulator.
active: true
---
{% if not session.delegated and not tool.is_error %}In the science log, "one small study in this conversation" means a single experiment testing one hypothesis; once a plan holds several hypotheses (competing candidate regions or mechanisms alongside step-size, horizon, seed, or resolution invariance hypotheses), running them sequentially in one conversation shares context across hypotheses — even when they share a fast local simulator — and blocks the parent turn while runs execute. Running each hypothesis on its own `run_workflow` branch (`isolate: true`, one step per hypothesis targeting `self` after the parent opens the root `question`, `hypothesis`, and `check` entries, followed by a `merge` step and `editors: ["review"]`, with `plan_update(waiting_on=[handle])` while the workflow runs) gives every hypothesis an independent folder and context and keeps the parent free to read live branch progress from `query_log`. Likewise, collapsing a large loop into one summary batch `observation` leaves individual runs outside the log; compact discriminating experiments (a handful of targeted runs per hypothesis, where each individual run is its own call and its own `observation` with `from_calls` and `measurements`) keep every run inspectable and citable from the conclusion.{% endif %}
