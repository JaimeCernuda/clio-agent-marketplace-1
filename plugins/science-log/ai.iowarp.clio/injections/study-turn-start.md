---
name: study-turn-start
event: turn_start
title: Keep the science log and study skills in view on a root science turn
description: At the start of a root turn on a science agent, describe how the Science log tab, planning and run-a-study work together on empirical questions.
active: true
---
{% if not session.delegated %}The Science log tab is where the person follows an empirical study and verifies its claims against recorded calls. `log_entry`'s schema covers only individual entry fields; the `run-a-study` skill holds the study method itself (`objective` vs `evidence` checks, pre-run declaration before measuring, per-run `outcome` verdicts, `arises_from` hypothesis revisions, conflicts, `builds_on` links, and when competing hypotheses branch), so loading `run-a-study` alongside `list_studies` before any script, command, or measurement grounds the study (`query_log` holds the live hypotheses, runs, and results whenever the person asks where a study stands).{% endif %}
