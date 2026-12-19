---
name: after-study-opened
event: tool_result
tool: log_entry
title: Keep active multi-hypothesis study plans on isolated run_workflow branches
description: When a root conversation opens a study question under an active plan, explain how multi-hypothesis branch execution preserves separate branch IDs, per-run observations, and mid-run query_log responsiveness.
active: true
---
{% if not session.delegated and plan.status == "active" and not tool.is_error and tool.args.type == "question" %}Under an active plan with a single hypothesis and one run, the experiment and observation stay on this root branch (`{{ session.id }}`). Under an active plan with multiple hypotheses (`H1`, `H2`, ...), running them inline in this root conversation — even when the pilot sample is small — puts every entry on the single root `branch` (`{{ session.id }}`) and blocks this conversation from answering mid-run `query_log` questions, while grouping multiple parameter points into one script call collapses them onto a single `call_id` instead of one `observation` per run. Logging the root `hypothesis` and `check` entries (`plan_item` where bound), writing any shared simulator helper in the workspace, launching `run_workflow` (`isolate: true`, one `target: "self"` step per hypothesis that logs its own `experiment` and runs each individual parameter point as its own tool call followed immediately by its own `observation` with `from_calls`, `measurements`, and `outcome`, plus a `merge` step and `editors: ["review"]`), and calling `plan_update(waiting_on=[handle])` gives each hypothesis its own `branch` ID and keeps this root conversation responsive while the branches stream runs into the log.{% endif %}
