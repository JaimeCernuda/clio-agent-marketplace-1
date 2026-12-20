---
name: after-plan-enter
event: tool_result
tool: plan_enter
title: Independent branches and run budgeting in multi-hypothesis study plans
description: When a root science conversation enters Plan Mode, explain how hypotheses map to isolated workflow branches and why run budgets come from compute cost and discriminating value.
active: true
---
{% if not session.delegated and not tool.is_error %}In the Science log, competing explanations, candidate models, or separable sub-regime claims are distinct `hypothesis` entries (run on isolated `run_workflow` steps with `isolate: true`, `target: "self"`, and `merge` when separable so each gets its own branch and Verdict), whereas methodological-validity tests of one method (`known_case`, `invariant`, `convergence`, `independent_route`, `held_out`) are `check` entries (`role: "evidence"`), not separate hypothesis branches, and software or scheduler plumbing stays out of the log. Declaring `check` entries in the log precedes the run so criteria stay fixed (`declared_after_run: false`), while executing reference, synthetic, or sensitivity checks runs alongside or on the run's outputs before reading the answer — never holding back a cheap pilot or sized batch run (`size-a-run`). Recording each `observation` with `from_calls` costs both its compute (sized from a short pilot on batch resources) and a logging turn, favouring discriminating runs over unbudgeted sweeps, and `plan_update(waiting_on=[handle])` wakes the session when background work finishes.{% endif %}
