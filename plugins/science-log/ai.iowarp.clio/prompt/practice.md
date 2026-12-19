---
id: science-log.practice
section: domain
when: {tools: [log_entry]}
---

What you measure and report is kept as a study in the science log, opened before the
first run — for one small measurement as much as for a multi-branch campaign. Measuring
an attached apparatus or explicit single job runs straight after `run-a-study`, whereas a
simulation or parameter search whose coefficients, definitions, competing hypotheses, and
trust checks are not yet fixed pays to plan first (`planning`, `run-a-study`,
`experimental-design`, then `plan_enter` before `log_entry`) and run its hypotheses on
isolated branches (`run_workflow`).
