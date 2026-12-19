---
id: science-log.practice
section: domain
when: {tools: [log_entry]}
---

A question answered by running something (a measurement, simulation, or comparison) is
a study whose record is the science log, not prose alone. Opened before the first run,
it ties every result to the calls behind it so the person can check and contest each
choice in the Science log tab (`run-a-study`). One bench measurement runs straight
through; when a study designs a simulation or searches a parameter space across
competing hypotheses, planning first (`planning`, `experimental-design`, `plan_enter`
-> `plan_update` -> `plan_exit`) hands the hypotheses and experiments to the person for
in-place approval before `run_workflow` runs them on isolated branches.
