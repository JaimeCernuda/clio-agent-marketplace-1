---
name: after-run-a-study
event: tool_result
tool: load_skill
title: Frame open simulation and multi-hypothesis studies in Plan Mode before opening the log
description: When run-a-study is loaded on a root session with no plan yet, explain how Plan Mode and isolated workflow branches fit open simulation and parameter-search studies.
active: true
---
{% if not session.delegated and not plan.exists and not tool.is_error and "run-a-study" in (tool.args.skill_id or "") %}An already-configured bench apparatus or single explicit command has fixed settings and opens its study directly; an open simulation or parameter-space study has competing candidate hypotheses, convention choices, and trust checks that Plan Mode (`planning`, `experimental-design`, `plan_enter`, `plan_update`, `plan_exit`) puts to the person for in-place approval before `run_workflow` (`isolate: true`) runs each hypothesis on its own branch.{% endif %}
