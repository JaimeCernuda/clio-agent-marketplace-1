---
name: after-plan-update
event: tool_result
tool: plan_update
title: Acceptance checklist binding in draft study plans
description: When a root science session writes or revises a draft plan, explain how acceptance checklist lines bind verbatim to check entries after approval.
active: true
---
{% if not session.delegated and plan.status == "draft" and not tool.is_error %}After plan approval, `log_entry(type="check", fields={"plan_item": n, ...})` copies line `n` of `## Acceptance checklist` verbatim as the check's `statement` (with `role: "evidence"` unless the person set a target on the result that the line asks to hit), so each checklist line states a concrete scientific or methodological criterion grounded in the study's planned runs rather than software or packaging mechanics.{% endif %}
