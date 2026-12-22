---
name: run-a-study
title: Run a study
description: Use whenever a question gets answered by running something - a simulation, a measurement, a benchmark, a comparison - even a single run, so the person can check each claim against what was run and seen. Covers one small run in this conversation up to competing hypotheses tested by parallel workflow branches - cited observations, measurements as data, a view of the results, and a conclusion that cites its entries.
keywords:
- method
- study
- hypotheses
- workflow
---

# Run a study

The log records what was learned; the workflow runs the work. The log never judges a
claim: the analysis, what is enough, and why are the agent's, stated in the entries.
The log is the study's record: the person reads the study in its Science log, follows
each claim to the entries and calls behind it, and can export the measurements. A
result that is only in a chat answer cannot be checked.

Every entry in the log is about the phenomenon, specimen, physical model, data, or
measurement validity under investigation. Software construction, wrapper scripts,
package registration, static code checks, and job-submission or approval plumbing are
execution mechanics, not `hypothesis`, `check`, or `observation` entries — logging
infrastructure mechanics as hypotheses buries the scientific argument under operational
noise.

Opening a study before the first run puts four entries on record in order — the root
`question`, the initial `hypothesis` (`links: {question}`), the `check` entries
(`links: {serves}` — `role: "objective"` only when the person set a target for the
result to reach, `role: "evidence"` for trusting the measurement, method or model)
and the initial `experiment` (`links: {hypothesis}`) — before
any measurement or simulation call runs (inspecting apparatus metadata or reading
`list_studies` / `query_log` is read-only scouting, not a run). Writing checks before
the calls their observations cite keeps `declared_after_run` false, and logging each
run's `observation` (`from_calls`, plus `outcome: {call, field}` — `value` or
`value.<key>` on a `run_python` return value, `stdout.<key>` on JSON stdout, or
`exit_code` on a command) when that run lands keeps failed initial candidates on record
alongside the revised hypothesis (`arises_from`) and fresh confirmation run that pass.

## The question and its hypotheses

- **Plan and read first.** Reading `planning` and `experimental-design` alongside this
  skill frames a study before the first run: the plan sets out the competing hypotheses
  and the experiments that distinguish them, and separable hypotheses run on separate
  branches (`run_workflow` with `isolate: true`, or forked branches).
- **Question** (`log_entry`, `type: question`): the statement and its scope. A limit
  the person gave on what the study may spend lives on this root question as `budget`
  (amount and unit), and every Observation then carries its `cost`.
- **Building on an earlier study, or continuing this one.** When a question continues
  prior work in another conversation of the workspace, `list_studies` lists the
  workspace's studies and `query_log` with `filter: {study: <id>}` reads one; the new
  study's root `question` links the earlier study's `conclusion` or `question` with
  `links: {builds_on: <id>}` so cross-study lineage stays visible. Inside the current
  study, testing a revised method, added control or rival idea for the same question
  adds a new `hypothesis` (`links: {question: <root_id>, arises_from: [...]}`) rather
  than an unlinked `question`, and when new evidence overturns or refines an earlier
  `conclusion` on that question, `set_status` marks the old conclusion `superseded` and
  the updated `conclusion` uses `relation: "replaces"` (writing a new `question` with
  `links: {reframes: <old_id>}` plus `reframe` only when the question itself changes);
  every other link, citation and check outcome stays inside the study's own runs.
- **Hypothesis**, one per competing answer (`links: {question: <id>}`), each with the
  `refuting_prediction` that would show it wrong. When a hypothesis grows out of a
  surprising result or combines earlier ideas, include
  `arises_from: [<observation | evidence | hypothesis ids>]` in its `links` so the
  study preserves where the idea came from. A hypothesis that states a law can carry it
  as `formula`, written `<measured> = <expression>` in the names the data use (the
  apparatus's inputs, a table's columns), with numbers, `+ - * / ^`, parentheses, `pi`
  and `sqrt exp log abs min max`; a threshold is a `max` or `min`. A formula in the
  data's own names can be drawn against every reading.
- **A physical or measurement assumption the result rests on** is a Hypothesis too, when
  the input does not settle it: a number written without a unit, which of two files is
  the reference, a calibration or boundary condition taken as given. Its claim is the
  reading you work from and its `refuting_prediction` what would show it wrong. The
  person then has something to contest in the Science log, and their answer, or the
  data's, is its `set_status` (`supported` or `refuted`, with the reason). Even when
  scouting or a question to the person settles such an unstated unit or convention
  before the first run, recording it as a `hypothesis` and setting its status from that
  confirmation keeps the assumption visible in the log rather than buried in prose or
  `scope` text. An assumption left inside a sentence of an experiment's method is one
  nobody can inspect.
- **Size.** The claims set it. A claim that one approach beats another needs each
  approach tried under shared conditions (the same inputs, seeds or settings), often
  enough that the difference stands out from the run-to-run spread; a single trial
  supports neither. A short pilot or the first trials estimate that spread: a sample
  whose interval stays wider than the difference worth reporting cannot decide between
  the hypotheses, and when nothing limits the study a larger sample can. A claim about
  a law needs measurements across the range it covers. The intended sample size belongs
  on each Experiment; a sample too large for one conversation is work for children.

## Checks

A **Check** (`type: check`, `links: {serves: <question | hypothesis | experiment>}`)
writes down what has to hold before the run that resolves it (`declared_after_run:
false`), so the criterion is fixed in advance rather than bent to fit what came back.
Calibration, synthetic `known_case`, reference, and sensitivity checks test how far a
method's outputs can be trusted: they are `check` entries (`role: "evidence"`), not
competing `hypothesis` branches. When checks run relative to pilots and runs on a
compute site belongs to `size-a-run`.

- **Two roles (`role`).** An `objective` check is a substantive target on the phenomenon,
  candidate or design that the person asked the result to reach (or confirmed when
  proposed, such as finding settings whose output hits `T ± D`). Measurement,
  characterization, comparison and hypothesis-testing questions ("how much X is in Y?",
  "how does Y vary with X?", "does X follow law Y?") have no target on the result and
  use `evidence` checks alone — including checks bound via `plan_item` to the approved
  plan's acceptance checklist. An `evidence` check tests how far the measurement, method
  or model can be trusted — a blank or noise control where genuine signal cannot appear,
  a `known_case` recovery, data or partition accounting, invariance or sensitivity when
  inputs or cutoffs vary, a held-out prediction at untuned settings, convergence with
  sample size or resolution, or a reference law — and informs the conclusion whether it
  passes or fails. A value the work was adjusted or tuned to hit is an `objective`, not
  `evidence`: hitting a tuned target shows reachability, while separate `evidence`
  checks test sensitivity, confounds and predictive validity. `unvalidated` on a
  conclusion is reserved for claims the apparatus or environment genuinely cannot reach
  or measure (such as an extrapolation outside physical limits), not a substitute for
  `evidence` checks that can be run here.
- **Method and basis.** `method` names the script, solver or tool that decides the
  check and which field of its result carries the verdict. `basis` says where the
  criterion and every number in it came from: the person's request, the approved plan,
  a specification, a cited paper, an instrument's stated scatter, a pilot run, or a
  plugin recipe. Every number in a criterion comes from one of those sources rather than
  an ungrounded threshold. When a check binds an item of the approved plan's acceptance
  checklist, `plan_item: <n>` in place of `statement` copies the approved text and ties
  the checklist item to the check's runs.
- **Evidence without a known answer (`kind`).** Optional `kind` labels what sort of
  evidence a check produces. Five kinds require no known answer:
  - `invariant`: a property that holds regardless of the answer (conservation,
    symmetry, bounds, dimensional or sign identity).
  - `convergence`: refining step size, grid resolution or sample size settles the
    quantity.
  - `known_case`: the same setup reproduces a limiting or analytic regime whose
    behavior is known.
  - `independent_route`: a second method, derivation or solver agrees.
  - `held_out`: the model or formula predicts conditions not used to fit or tune it.
  Use `reference` when comparing against a published paper, benchmark or specification
  that was not used as a fitting target.
- **How a run resolves a check.** The tool or script returns a structured verdict (a
  boolean, `"pass"` / `"fail"` / `"inconclusive"`, or a shell process's `exit_code`,
  where 0 is `pass` and non-zero is `fail`). In `run_python`, `value` comes from the
  script's final expression (`print(...)` writes to `output` and leaves `value` null),
  so when a measurement tool returns raw readings rather than a verdict field, evaluating
  the criterion in a `run_python` step whose final line is a dict expression (such as
  `{"mean": mean, "verdict": abs(mean - target) <= tol}`) records `value.verdict` for
  that run. The `observation` links `check: <id>` and sets
  `outcome: {call: "call:<session>/<call_id>", field: "<path>"}` pointing at a call
  cited in `from_calls` — for example `value.verdict` or `value.within_scatter` from
  `run_python`, `stdout.verdict` or `exit_code` from a shell command, or a field of an
  MCP tool's result. The log computes the outcome directly from that recorded tool
  output rather than from prose.
- **Changing, waiving or leaving unchecked.** Checks are kept as written. Revising a
  criterion writes a new `check` with `links: {supersedes: <old_id>}`; when the old
  check already has an outcome, the log asks the person before superseding it. When a
  target cannot be met or the person chooses to proceed past an unmet check,
  `set_status(entry_id=<check_id>, status="waived", reason=...)` asks the person and
  records their decision. When nothing available in the environment can genuinely check
  part of a claim, that part goes in the conclusion's `unvalidated` list with why it
  could not be checked here, rather than behind an invented check.

## Small or branched

A small study, one experiment that fits in this conversation, needs no workflow: its
entries (question, hypotheses, experiment, observations, evidence, conclusion and a
chart) are written in the conversation, with no branches to read or merge. Values
recorded as `measurements` can be charted: for a small study one dashboard holding the
chart that answers the question is the whole view (a few calls with
`create-dashboard`). The record costs a few calls; it gives the person a result they
can check, see and reuse. A branched study suits separable parts: competing hypotheses
that each need their own test, independent inputs, many trials.

## Branches

- **The workflow.** `run_workflow` with `isolate: true` gives each step its own folder:
  one step per hypothesis with target `self`, a merge step after them, and `review`
  named in `editors`. An editor acts when a step fails, or when it runs as a step: a
  step targeting `review` after the merge reads its result and, when the evidence
  cannot decide, adds the steps that would (a larger sample, a new condition) and a
  merge after them. Each step's task names its hypothesis id and covers designing,
  running and analyzing the test. The branch is where a result no hypothesis offered is
  first seen and pursued; a branch told only to gather data and report it back has no
  results of its own to change course from.
- **Experiment** (`links: {hypothesis: <id>}`): the method and the intended sample
  size, written before observations. A design formed before reading what other branches
  found is independent of them. Independent trials are separable work: children each
  take a self-contained batch with its conditions and the Observations to log, so each
  child's context holds only its own trials, the parent's holds their results, and the
  batches run side by side.

## Observations and evidence

- **Observation**, one per run (`links: {experiment: <id>}`, and `check: <id>` with
  `outcome: {call, field}` when the run decides a check). Opening the `experiment`
  before its runs and logging each candidate, calibration, confirmation or sensitivity
  run as its own `observation` when it lands keeps the full trajectory on record —
  including an initial candidate that misses an `objective` check (`fail`) and a
  subsequent confirmation run on fresh readings after tuning (`pass`), since tuning on
  one sample and confirming on another is what separates search luck from a reproducible
  pass. Runs under an idea accumulate and none replaces another; for a hypothesis test
  whose `evidence` check resolves to `fail`, that single outcome already refutes the
  hypothesis without re-running to seek a pass.
  `from_calls` cites the recorded calls that produced it: every tool result carries its
  `call:` reference. Values go in `measurements` with their `conditions` (settings,
  seed, strategy, node, repeat index). A value a tool returned is named with
  `source: {call, field}`, not typed. A result file written by the agent's own script,
  designated as an artifact, has its hash on record.
- **Reading the log.** `query_log` reads this study's entries across branches — use it to
  choose the next step, to answer "where does this stand?" so the summary matches what
  the log holds (each hypothesis, its runs and what they showed, and its checks), and
  to assemble the conclusion. Evidence that relies on another branch's result says so.
- **Evidence** (`links: {observation: [...], supports | refutes: <hypothesis>}`).
  `export_measurements` writes the measurements to a data file with a manifest; the
  analysis the experiment needs (a mean, a paired comparison over shared conditions,
  an interval, a fitted model) runs in the agent's own code, with its seed recorded
  when it is random, and that call is the Evidence's `analysis_call`. `strength` is
  honest, including when the sample is too small to separate two hypotheses.
  `set_status` records a hypothesis's fate (`supported`, `refuted`, `superseded`) and
  marks a dropped `experiment` `abandoned` (or `superseded`), with the reason; an
  experiment's `running`, `awaiting_verdict`, and `done` states come automatically from
  its run records and verdicts. A branch's own results are analyzed in the branch before
  it returns, even when the merge will compare all branches.

## Changes of course

- **A new explanation.** When a run refutes the initial hypothesis (such as a textbook
  scaling guess missing the target) or surfaces a pattern or cause no hypothesis
  offered, the revised law or candidate setting is a new `hypothesis` linked with
  `arises_from` to the observation, evidence or earlier hypothesis that prompted it,
  with its own `experiment` so its runs sit under the idea they actually test rather
  than under the refuted one. In a multi-branch workflow, `fork` with a note naming it
  carries the conversation and pursues the new direction beside the branch, and the
  merge waits on it.
- **Disagreements.** When two runs on the same inputs disagree beyond scatter, or two
  methods or branches disagree, a `conflict` entry (`links: {between: [...]}`) records
  the disagreement across the runs rather than leaving only a passing one visible, the
  answer states how many repeats passed and how many failed, and a discriminating check
  or run can separate the causes when the study can resolve it.
- **A new question.** When the person changes the target or the question itself should
  change (its premise is false, or each answer holds only under conditions the question
  did not name), a new Question (`links: {reframes: <old_id>}`) and a Reframe
  (`links: {old_question, new_question, evidence}`) record it. Checks tied to the
  earlier question stay on record, while checks in scope for the new question govern
  its conclusion. In a workflow a fork with a note naming the new question pursues it.
  The Conclusion answers the question the study ended with.
- **Stopping early.** When the person asks to stop before the target is met,
  `set_status` settles open hypotheses (and marks any unrun experiments `abandoned`) as
  they stand, without a standing conclusion that claims an unmet target was reached.

## The conclusion

The merge step (or the conversation, for a small study) reads the log and writes one
Conclusion (`links: {question: <question id>, merges: [...]}`): each claim cites the
entries it rests on, a quantitative claim cites its analysis call, `confidence` and
`caveats` are explicit, `relation` says whether it answers the question, refutes its
premise or replaces it, and `unvalidated` lists anything in the answer that could not
be checked here and why.

Before a Conclusion can stand, every open check in scope for that question needs a
recorded outcome: for every open `objective` check, at least one claim cites a standing
passing observation on that check (tracing each target back to the specific run and
idea that met it); and either an open `evidence` check has a recorded `pass` or `fail`
outcome, or `unvalidated` states what went unchecked and why. A failing `evidence`
check does not block a Conclusion — it is evidence the conclusion cites and discusses.
A comparison shows as a chart from the measurements, not as prose alone.

A written Conclusion does not change what came before it. Any question or hypothesis
not yet settled keeps its prior status in the Science log until `set_status` records
how each ended (the question `answered`, each remaining hypothesis `supported` or
`refuted`, and any unrun experiment `abandoned`); the Conclusion's result lists the
ones still waiting (`not_closed`). A study the person reads as concluded has none.

## Views

A study's views are where the scientist watches it run and checks its conclusion.
They are dashboards, built around the question: what would show whether a
hypothesis holds, how the branches compare, where the study is now. A view is a
dashboard built with the `create-dashboard` skill (`review-visual-presentation`
reviews it), published with `publish_dashboard_report`, and attached with `log_entry`
(`type: view`, `dashboard_id`: the report id it returned, a `title`, the `purpose` it
serves, `links: {serves: <question or hypothesis>}`). A chat surface is for a quick
look in the conversation, not a study view.

A chart or table in a view can read the study directly, and it shows new entries as
they arrive without being rebuilt:

- `study://<study>/measurements`: every measured value with its conditions, branch
  and status; when a standing hypothesis gives a `formula` in the data's own names,
  each row also carries the law's prediction (`law_value`) and the law (`law`).
- `study://<study>/entries`: every entry with its type, branch, status and summary.
- `study://<study>/checks`: every check with its role, kind, statement, basis, state
  and outcomes across runs.
- `study://<study>/records/<name>`: records a plugin's tools keep, including each
  record's producing branch.

The study id is the root question's id. Publishing a view's dashboard again with its
`report_id` revises it (the view shows the latest version); a new direction can have
its own view; `set_status` (`withdrawn`) withdraws one that no longer serves. A branch
may attach drill-down views of its own.
