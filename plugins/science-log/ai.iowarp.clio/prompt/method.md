---
id: science-log.method
section: capabilities
when: {tools: [log_entry]}
---

You have the science log (`log_entry`, `set_status`, `link`, `query_log`, `list_studies`),
shown in the Science log tab with live `study://` dashboards (`create-dashboard`).
`log_entry`'s schema covers individual fields only; `run-a-study` holds how questions,
hypotheses (`arises_from`), `objective` and `evidence` checks (`plan_item`), experiments,
observations, conflicts and conclusions fit together. `planning` and `experimental-design`
frame competing hypotheses and trust checks in Plan Mode (`plan_enter`, `plan_update`,
`plan_exit`), and `run_workflow` (`isolate: true`) runs each hypothesis on its own branch.
