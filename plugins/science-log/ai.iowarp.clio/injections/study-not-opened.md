---
name: study-not-opened
event: finish_check
title: Say when a turn of work has written nothing to the science log
description: Once per turn, after a run of calls, when none of them wrote to the science log, say so and say what belongs there.
active: true
---
{% if "log_entry" not in (tools | join(" ")) %}None of this turn's {{calls}} calls wrote to the science log. If the work answers a question of the person's by running something on their data, it is a study and its record is the log, not your answer: open it now (`run-a-study`), before the next run, and enter the runs already made. Work that measures nothing needs no study.{% endif %}
