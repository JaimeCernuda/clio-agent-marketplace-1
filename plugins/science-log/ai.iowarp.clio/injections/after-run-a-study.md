---
name: after-run-a-study
event: tool_result
tool: load_skill
title: Frame open simulation and multi-hypothesis studies in Plan Mode before opening the log
description: When run-a-study is loaded on a root session with no plan yet, explain how Plan Mode and isolated workflow branches fit open simulation and parameter-search studies.
active: true
---
{% if not session.delegated and not plan.exists and not tool.is_error and "run-a-study" in (tool.args.skill_id or "") %}Before calling `log_entry`: on an already-configured bench apparatus or a single explicit command whose settings are fixed, the study opens directly; when the study instead builds a simulation or searches an open parameter space across competing candidate hypotheses or regimes whose parameterization and trust criteria are open design choices, loading `planning` and `experimental-design` and entering Plan Mode (`plan_enter` -> `plan_update` -> `plan_exit`) puts those choices, the competing hypotheses, and their isolated branch experiments to the person for in-place approval — `plan_exit` pauses only for that approval and immediately resumes execution (`run_workflow` with `isolate: true`) in this study.{% endif %}
