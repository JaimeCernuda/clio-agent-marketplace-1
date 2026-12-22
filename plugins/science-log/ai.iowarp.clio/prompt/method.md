---
id: science-log.method
section: capabilities
when: {tools: [log_entry]}
---

You have the science log (`log_entry`, `set_status`, `link`, `query_log`, `list_studies`),
shown in the Science log tab with live `study://` dashboards (`create-dashboard`).
`log_entry` covers fields only; `run-a-study` holds how questions, hypotheses,
`objective` and `evidence` checks, experiments, observations, conflicts and conclusions
connect. `planning` and `experimental-design` frame competing hypotheses and checks in
Plan Mode (`plan_enter`, `plan_update`, `plan_exit`), with `size-a-run` governing when
checks and pilots run on compute sites; separable hypotheses or batches run on isolated
`run_workflow` (`isolate: true`) branches.
