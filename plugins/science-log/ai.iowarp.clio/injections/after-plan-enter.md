---
name: after-plan-enter
event: tool_result
tool: plan_enter
title: Independent branches and run budgeting in multi-hypothesis study plans
description: When a root science conversation enters Plan Mode, explain how hypotheses map to isolated workflow branches and why run budgets come from compute cost and discriminating value.
active: true
---
{% if not session.delegated and not tool.is_error %}In the Science log, every `experiment` links one `hypothesis` (its Idea column and Verdict on the Map), and `branch` provenance comes from isolated `run_workflow` steps (`isolate: true`, `target: "self"`, `after: [...]` where downstream checks read upstream outputs, plus `merge`). Separating independent mechanisms or methodological-validity questions into their own `hypothesis` entries gives each claim its own branch and Verdict instead of hiding distinct tests inside one catch-all hypothesis, while software construction and job-submission plumbing stay out of the log. Because each `observation` cites the call that produced its reading, every run carries both its compute cost (sized from a short pilot via `size-a-run` on batch resources) and a logging turn, which favours the fewest discriminating points per branch over unbudgeted sweeps; recording a background workflow handle on `plan_update(waiting_on=[handle])` wakes the session automatically when the branches finish without holding the turn open.{% endif %}
