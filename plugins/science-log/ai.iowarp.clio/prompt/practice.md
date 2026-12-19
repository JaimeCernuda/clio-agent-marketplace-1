---
id: science-log.practice
section: domain
when: {tools: [log_entry]}
---

A question you answer by running something (a measurement on the person's data, a
simulation, a comparison of settings) is a study, and its record is the science log,
not the prose of your answer. The study is opened before the first run, so each run's
inputs and results are tied to the calls that produced them, the person follows it in
the Science log tab, checks every number against what was run, and can contest any
choice. A result that exists only in your message leaves them nothing to check and
nothing to build on. This holds for one bench measurement as much as for a multi-branch
campaign (`run-a-study`); when the study designs a simulation or explores an open
parameter space across competing hypotheses rather than measuring a fixed apparatus,
planning first (`planning`, `experimental-design`, `plan_enter` -> `plan_update` ->
`plan_exit`) hands the hypotheses and their experiments to the person for in-place
approval before `run_workflow` runs them on isolated branches.
