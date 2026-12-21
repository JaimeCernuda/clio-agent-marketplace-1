---
name: after-run-a-study
event: tool_result
tool: load_skill
title: Frame open multi-hypothesis studies in Plan Mode before opening the log
description: When run-a-study is loaded on a root session with no plan yet, explain when a study opens inline versus settling hypotheses and check bases in Plan Mode first.
active: true
---
{% if not session.delegated and plan.status not in ["approved", "active", "done"] and not tool.is_error and "run-a-study" in (tool.args.skill_id or "") %}A single direct measurement or calibration on a fixed apparatus has one experiment and opens its study inline; a study with unsettled modeling choices, competing mechanisms, or distinct methodological-validity questions (`convergence`, `invariant`, `held_out`) benefits from framing its hypotheses and `check` bases in Plan Mode (`planning`, `experimental-design`) before opening the study; `size-a-run` governs when checks and pilots run. Only scientific, physical, or measurement claims belong as `hypothesis`, `check`, or `observation` entries — software setup and batch-submission mechanics stay out of the log.{% endif %}
