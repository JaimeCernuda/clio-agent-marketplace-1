---
name: study-turn-start
event: turn_start
title: Keep the science log and study skills in view on a root science turn
description: At the start of a root turn on a science agent, describe how the Science log tab, planning and run-a-study work together on empirical questions.
active: true
---
{% if not session.delegated %}{% if plan.status in ["active", "done"] %}In an active study, `query_log` holds the live hypotheses, branches, runs, and outcomes recorded across every branch so far; reading `query_log` before answering where a study stands keeps mid-run reports faithful to what is in the log.{% else %}The Science log tab is where the person follows an empirical study and verifies its claims against recorded calls. `log_entry` writes permanent study entries immediately while its schema covers only individual fields, and `approved_in_plan` on a check exists only when an approved plan precedes `log_entry`: `run-a-study` (`load_skill`) alongside `list_studies` grounds the study graph (`objective` vs `evidence` checks, pre-run declaration, per-run `outcome` verdicts, `arises_from`, `builds_on`, and branching) before `log_entry` or any script runs, and on an open simulation or parameter-regime question whose equations, scaling, candidate regime bands, and trust checks are not fixed by an apparatus, `planning` and `experimental-design` in Plan Mode (`plan_enter`, `plan_update`, `plan_exit`) settle those hypotheses and branches before `log_entry` opens the study (`query_log` holds the live state whenever the person asks where a study stands).{% endif %}{% endif %}
