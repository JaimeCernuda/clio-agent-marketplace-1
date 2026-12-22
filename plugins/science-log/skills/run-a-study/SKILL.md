---
name: run-a-study
title: Run a study
description: Use when you answer a person's question by running something on data or a model - a measurement, an analysis, a simulation, a comparison - even a single run, so each claim in the answer can be traced to what was run. Not needed for reading files, setting up software or tools, or answering from what is already known.
keywords:
- method
- study
- hypotheses
- evidence
---

# Run a study

A study is the record of how a question was answered: what was asked, which answers
were possible, what was run, what came back, and what it adds up to. The person reads
it in the Science log tab and can follow any claim back to the calls that produced it.
An answer that exists only in the chat can't be checked that way, which is why the
work goes in the log as it happens rather than being summarized at the end.

The log keeps the record; it doesn't judge it. What to run, what counts as enough and
what the results mean are your calls, and the entries say why you made them.

## What belongs in it

Entries are about the thing being studied: the sample, system, model or data, and how
far the measurement or method can be trusted. Installing software, writing wrapper
scripts, moving files and submitting jobs are how the work gets done, not what it
found. Leaving them out keeps the scientific argument readable.

## The shape of a study

`log_entry` writes one entry. Its description lists every type's exact fields and
links. In plain words:

- **question**: what the person asked, and its scope. A limit they set on what the
  study may spend is its `budget`.
- **hypothesis**: one possible answer, with the result that would show it wrong
  (`refuting_prediction`). A wrong answer that can be ruled out is more useful than a
  vague one that can't. When the question has several plausible answers, write one
  hypothesis for each. An assumption the result depends on and the input doesn't
  settle (a unit, a reference, a setting taken as given) is also a hypothesis, so the
  person can see it and contest it.
- **check**: something that has to hold for the result to be trusted or accepted,
  written down before the run that decides it (more below).
- **experiment**: how a hypothesis will be tested, and how many runs it needs.
- **observation**: one run and what came back, citing the calls that produced it.
- **evidence**: what one or more observations mean for a hypothesis (`supports` or
  `refutes`), and how strong that is.
- **conclusion**: the answer, each claim citing the entries it rests on.

Write them roughly in that order, each as soon as it's true. The question, hypotheses,
checks and the first experiment come before the first run: deciding what would count
as an answer after seeing the numbers is what the record exists to prevent. Looking
around first (listing files, reading metadata, `list_studies`, `query_log`) isn't a
run and can come before.

For a question that builds on an earlier study in this workspace, `list_studies` finds
it and the new question links to it with `builds_on`.

## Checks

A check states, before the run, what result would count. Its outcome is copied from
the run's own output, never from your summary of it, so it records what actually came
back. The log notes when a check was written after the run it cites.

Each check has a `role`:

- `evidence`: is the measurement, method or model trustworthy here? Examples are a
  control where no signal should appear, a case with a known answer, a sensitivity
  test (does the answer move when a setting that shouldn't matter is changed?),
  agreement between two independent methods, or convergence as resolution or sample
  size grows. A failing evidence check doesn't block the conclusion; it is something
  the conclusion reports.
- `objective`: a target the person asked the result to reach. Most questions that
  ask "how much", "how does it vary" or "is it true" have no target; their checks
  are all `evidence`.

`method` says what decides the check and which field of its output holds the verdict.
`basis` says where the criterion and its numbers came from (the person, the approved
plan, a specification, a paper, an instrument's stated precision, a pilot run). A
threshold with no source can't be defended later. When the approved plan has an
acceptance checklist, `plan_item: n` makes line n the check's statement.

To record an outcome, the run has to return a verdict the log can read: true or false,
`"pass"`, `"fail"` or `"inconclusive"`, or a command's exit code. If a tool returns raw
numbers, compute the verdict in a short script whose result carries it. The
observation then links the check and points at that field with
`outcome: {call, field}`.

Checks aren't edited. A changed criterion is a new check that `supersedes` the old
one. Waiving a check asks the person. Something nothing here can check goes in the
conclusion's `unvalidated` list with the reason, rather than behind a check that
can't really be run.

## Runs and what they show

Log each run as an observation when it lands, including pilots, failures and runs
that disagree. A record of only the runs that worked overstates the result.

- `from_calls` cites the calls behind it (every tool result carries its `call:`
  reference).
- `measurements` hold the values, each with its `unit` and the `conditions` it was
  taken under (settings, seed, input, repeat). A value a tool returned should name its
  `source: {call, field}` rather than be retyped, so it can be traced and isn't
  mistyped.
- `cost` records what the run spent when the question has a budget.

Evidence interprets observations. Run the analysis (a mean, an interval, a fit, a
paired comparison) in your own code and cite that call as `analysis_call`.
`export_measurements` writes the logged values to a data file for it. Be honest in
`strength`: if the sample is too small to separate two hypotheses, say so.

How many runs a claim needs depends on the claim. Saying one approach beats another
needs both run under the same conditions, often enough that the difference stands out
from run-to-run spread. A claim about a trend needs measurements across its range.
When the sample is too large for one conversation, hand batches to children or
workflow steps (see `coordinate-scientific-work`); each logs its own observations.

`set_status` records how things ended: a hypothesis `supported`, `refuted` or
`superseded`, and an experiment you dropped `abandoned`, each with the reason.

## When the course changes

- **A surprise.** A result no hypothesis expected is a new hypothesis, linked with
  `arises_from` to what prompted it and tested by its own experiment. Writing it
  straight into the conclusion would leave it untested.
- **Disagreement.** When runs or methods disagree beyond their spread, a `conflict`
  entry (`between`) keeps both visible. Say in the answer how many runs agreed.
- **A different question.** When the question itself turns out to be the wrong one, a
  new question linked with `reframes`, plus a `reframe` entry giving the reason,
  records the change. The conclusion answers the question the study ended with.
- **Stopping early.** When the person stops the work, settle each open hypothesis and
  experiment with `set_status` as it stands, and don't claim more than was shown.

## The conclusion

One conclusion answers the question. Each claim cites its entries, and a number cites
the analysis call it came from. `confidence` and `caveats` say how sure it is and why.
`relation` says whether it answers the question, shows its premise was wrong, or
replaces an earlier conclusion. `unvalidated` lists what couldn't be checked here.
`caveats` also name what the method can't see by design, such as values below what it
resolves or cases outside the range it looked at, because a reader assumes a result
covers everything unless told where it stops.

The log refuses a conclusion while a check in scope has no outcome, unless
`unvalidated` explains it. An objective check also needs a claim citing a passing run.
This keeps a stated answer from skipping what was agreed would decide it. After the
conclusion, settle what is still open (`not_closed` in its result lists it): the
question `answered`, and each hypothesis `supported` or `refuted`.

Show a comparison or trend as a chart, not just prose: a dashboard built with
`create-dashboard` and attached as a `view` entry. Its charts can read
`study://<study>/measurements`, `/entries` or `/checks` and update as entries arrive.
The study id is the root question's id.

## Reading it back

`query_log` returns what the study holds across every branch. Use it to decide the next
step, to answer "where does this stand?" from the record rather than memory, and to
assemble the conclusion.
