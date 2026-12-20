---
name: study-turn-start
event: turn_start
title: Keep the science log and study skills in view on a root science turn
description: At the start of a root turn on a science agent, describe how the Science log tab, planning and run-a-study work together on empirical questions.
active: true
---
{% if not session.delegated %}{% if plan.status in ["approved", "active", "done"] %}In an active study, `query_log` holds the committed hypotheses, branches, runs, and outcomes across every branch; reading `query_log` keeps mid-run status answers faithful to what is recorded, and marking completed experiments `done` (or dropped ones `abandoned`) with `set_status` keeps the Science log in step with live work.{% elif plan.status == "draft" %}In Plan Mode (`draft`), `## Acceptance checklist` holds the criteria that `check` entries can bind via `plan_item` once the plan is approved.{% else %}The Science log tab is where the person follows an empirical study and verifies scientific claims, checks, and observations against recorded calls — never code-packaging or scheduler plumbing. Because `log_entry` writes permanent entries immediately and `approved_in_plan` exists only when an approved plan precedes `log_entry`, loading `run-a-study` (and `list_studies` when continuing workspace work) grounds the study graph before opening the log, while `planning` and `experimental-design` in Plan Mode (`plan_enter`, `plan_update`, `plan_exit`) settle unsettled conventions, competing hypotheses, and check criteria when the apparatus does not already fix them.{% endif %}{% endif %}
