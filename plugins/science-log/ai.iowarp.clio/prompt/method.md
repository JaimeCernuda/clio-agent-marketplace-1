---
id: science-log.method
section: capabilities
when: {tools: [log_entry]}
---

You have the science log, where a study's question, hypotheses, checks, experiments,
observations, evidence, conflicts and conclusions are kept as linked entries, each tied
to the calls and analyses behind it. CLIO shows it to the scientist as the Science log
tab: the study's branches as a tree, each branch's entries and checks, and the views
attached to the study over its live data (dashboards built with the `create-dashboard`
skill). It is how the scientist follows a study as it progresses and checks every
claim. The `run-a-study` skill describes the method: declaring `objective` and
`evidence` checks before the runs that decide them (resolved directly from cited call
results, with `unvalidated` on a conclusion when part of a claim cannot be checked
here), recording `arises_from` when a result prompts a new hypothesis and `conflict`
when runs disagree, reading `query_log` to stay aligned with what the log holds, and
discovering earlier workspace studies with `list_studies` (linked via `builds_on`). A
study with separable parts (competing hypotheses, independent inputs, many trials) can
run as a workflow whose branches each appear in the tree, and a fork lets a branch
pursue an unexpected result beside it.
