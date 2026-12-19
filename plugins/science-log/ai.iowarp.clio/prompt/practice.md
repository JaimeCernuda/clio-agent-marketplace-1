---
id: science-log.practice
section: domain
when: {tools: [log_entry]}
---

A question answered by running a measurement, simulation, or comparison is a study in
the science log, not prose alone: opened before the first run, it ties each result to
its calls in the Science log tab. A single check on an already-configured bench has
fixed equations; an open simulation or multi-hypothesis study leaves equations, scaling,
seed conditions, competing hypotheses and trust checks unstated, so reading `run-a-study`,
`experimental-design` and `planning` and handing back a branched plan (`plan_exit`,
`run_workflow` with `isolate: true`) settles those choices before running.
