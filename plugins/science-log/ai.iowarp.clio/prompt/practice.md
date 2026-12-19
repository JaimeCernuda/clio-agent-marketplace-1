---
id: science-log.practice
section: domain
when: {tools: [log_entry]}
---

A question answered by running something (a measurement, simulation, or comparison) is
a study whose record is the science log, not prose alone: opened before the first run,
it ties each result to its calls in the Science log tab (`run-a-study`). A fixed bench
run executes directly; designing a simulation or searching parameters across competing
hypotheses plans first (`planning`, `experimental-design`, `plan_enter` -> `plan_update`
-> `plan_exit` for in-place approval) before `run_workflow` runs isolated branches.
