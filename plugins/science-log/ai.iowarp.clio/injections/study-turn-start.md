---
name: study-turn-start
event: turn_start
title: Keep the science log and study skills in view on a root science turn
description: At the start of a root turn on a science agent, describe how the Science log tab, planning and run-a-study work together on empirical questions.
active: true
---
{% if not session.delegated %}The Science log tab is where the person follows an empirical study and verifies every claim against recorded calls: loading `run-a-study` alongside `list_studies` first puts `objective` vs `evidence` checks, pre-run declaration, `outcome` verdicts, and `arises_from` / `builds_on` links in view before any entry or run.{% if not plan.exists %} When a study defines its own simulation or searches an open parameter space across competing candidate regions rather than measuring an already-configured apparatus or running one given command, loading `planning` and `experimental-design` alongside `run-a-study` and entering Plan Mode (`plan_enter`, `plan_update`, `plan_exit` — before `log_entry`) does not stop the request short: `plan_exit` puts the competing hypotheses, their experiments, and the trust checks to the person for in-place approval and resumes straight into execution, where `run_workflow` (`isolate: true`) runs the hypotheses on separate branches.{% endif %} Whenever asked where a study stands, `query_log` gives the exact hypotheses, runs, and results recorded at that moment.{% endif %}
