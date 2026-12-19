---
id: science-log.practice
section: domain
when: {tools: [log_entry]}
---

What you measure and report is kept as a study in the science log, opened before the
first run — for one small measurement as much as for a long campaign. A light study is
just `log_entry` calls in the conversation rather than a workflow, and loading the
`run-a-study` skill before opening it brings in how `objective` and `evidence` checks,
pre-run declaration (`declared_after_run: false`), per-run observations with `outcome`,
and revised hypotheses (`arises_from`) work together.
