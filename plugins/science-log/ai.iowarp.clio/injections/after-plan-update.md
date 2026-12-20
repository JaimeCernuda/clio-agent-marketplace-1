---
name: after-plan-update
event: tool_result
tool: plan_update
title: Ground hypothesis branches and bound checklist statements in draft study plans
description: When a root science session writes or revises a draft plan, explain how distinct hypotheses map to isolated workflow branches and how acceptance checklist lines bind verbatim to checks.
active: true
---
{% if not session.delegated and plan.status == "draft" and not tool.is_error %}In the Science log, each `experiment` belongs to one `hypothesis` (its Idea column and Verdict on the Map) and `branch` separation comes from isolated `run_workflow` steps (`isolate: true`, `target: "self"`), so distinct candidate-regime claims and distinct numerical, seed, horizon, or finite-domain invariance claims stand as separate `hypothesis` entries (`H1`, `H2`, ...) with 2–5 individually logged runs per branch rather than loose sensitivity runs under a single omnibus `H1` or a single-call Python batch loop. After approval, `log_entry(type="check", fields={"plan_item": n, ...})` copies line `n` of `## Acceptance checklist` verbatim as the check's `statement`, so checklist counts and sample sizes reflect the pilot runs that execute.{% endif %}
