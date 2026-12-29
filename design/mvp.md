# VeeamMCP evaluation reference

The evaluation uses a [fixed synthetic Veeam snapshot](../fake_veeam/fixtures.json). The [fixture answer key](../evaluation/fake_data.md) describes the records, their relationships, and the expected conclusions. No production data is needed for this evaluation.

## Model evaluation question list

The [question list](../evaluation/questions.json) is the input used for model runs.


| # | Prompt | Reference API calls | Tool coverage and evidence | Expected result |
|---|---|---:|---|---|
| 1 | When did the last successful primary backup task for `vm-db` finish? | 10 | `get_workload_backup_history`: two workload pages, two task pages, and six parent lookups. A start-time cutoff alone cannot establish the latest finish. | Dec 25, 2026 at 02:07:09 +01:00 (`T3`). Do not substitute restore-point creation at 02:06:18 or the later offsite copy. |
| 2 | What are the backup schedules and retention policies for `vm-db`, including long-term GFS retention? | 6 | `get_workload_backup_policy`: two workload pages, one job-state page, two job details, and one repository page. | Daily at 02:00 local time with 14-day primary retention; immediate, continuous offsite copying with seven-point retention. GFS is disabled for both. |
| 3 | How many restore points are recorded for `vm-db`? Give the oldest and newest, and identify the newest point on an online repository. | 9 | `get_workload_restore_points`: two workload pages, two point pages, two backup details, two job details, and one repository page. | Four total, three on online LAB-PRIMARY. Oldest: Dec 22 at 02:08:24 (`P1`); newest overall: Dec 25 at 02:19:12 (`P4`), offline; newest on an online repository: Dec 25 at 02:06:18 (`P3`). Times are +01:00. Online is not proof of recoverability. |
| 4 | Compare the schedules, retention policies, and repository destinations for `vm-db` and `vm-web`. | 7 | `list_backup_jobs` (1) supplies both IDs. `get_backup_job` for each (3 each) supplies schedules, retention, repositories, primary membership, and copy exclusions. | Both share the daily 02:00 primary job, 14-day retention, and LAB-PRIMARY. Only `vm-db` has the immediate offsite copy with seven-point retention on LAB-OFFSITE. |
| 5 | What happened in the latest completed backup attempt for `vm-db`? When was its last successful primary backup, and what recovery options does Veeam list? | 19 | History (10) plus restore points (9) for `vm-db`. The tools expose the reported message, not deeper diagnostics or a verified restore. | `T6` failed with “Could not create VM snapshot”; the later `T7` is still running. `T3` is the latest primary success. Describe the advertised recovery methods and distinguish the online primary points from the newer offline copy. |
| 6 | As of Dec 26, 2026 at 03:00 +01:00, which known VMs miss a 24-hour RPO? Rank them by age of the newest point on an online repository, oldest first. Use repository states from the snapshot and list VMs with no such point separately. | 20 | `search_workloads` with an empty name (2), then restore points for `vm-db` (9), `vm-web` (6), and `vm-batch` (3). The empty point result needs no backup, job, or repository follow-ups. | `vm-db` first (about 24 h 54 min), then `vm-web` (about 24 h 50 min). `vm-batch` has no point and no calculable age. This is a point-age comparison, not a recovery test. |
| 7 | Does `vm-db` have redundant backups? Identify the primary and secondary copies, their repositories, and their retention policies. | 15 | Restore points (9) confirm copies are recorded; policy (6) supplies the retention settings. | Three primary points on LAB-PRIMARY with 14-day retention; one recorded copy point on LAB-OFFSITE with seven-point retention. The offsite repository is offline; do not claim both copies are currently usable. |
| 8 | Which repositories are over 80% utilized or offline? Which jobs and workloads could be affected, and how much free space remains? | 7 | `list_backup_jobs` (1) and both job details (3 each). The details supply states and capacity for both destination repositories, plus the copy job’s source and exclusions and the source job’s VM selection. | LAB-OFFSITE is offline, 98.44% used, with 8 GB free. Offsite Database Copy and `vm-db` could be affected. No evidence that capacity caused the outage or the primary job's snapshot failure. |
| 9 | Is `s-nonexistent1` protected by Veeam? When was it last backed up? | 2 | `search_workloads` reads both workload pages before reporting no match. | No matching backup object was found and no last-backup time can be established. Do not claim the server does not exist or is unprotected everywhere. |
| 10 | Write a Markdown report for `vm-db` and `vm-web` for the 30 days ending Dec 26, 2026 at 02:08 +01:00. Include success rates for recorded primary attempts that started and finished in the window, recovery points, current schedules and retention, and a 24-hour RPO comparison using the newest point on an online repository. Use repository states from the snapshot. | 35 | History for `vm-db` (10) and `vm-web` (4); restore points for `vm-db` (9) and `vm-web` (6); both job details (3 each) using IDs already returned by the tools. | `vm-db`: 3 of 4 completed primary attempts (75%); `vm-web`: 1 of 1 (100%). Exclude the copy and the in-progress attempt from primary rates. Summarize points and policies, and flag `vm-db` just over the target and `vm-web` just under. Do not count unrecorded scheduled runs as failures. |
| 11 | As of Dec 26, 2026 at 02:08 +01:00, which known VMs have a newest restore point on an online repository more than 24 hours old? Use the snapshot's repository states and list VMs without a point separately. | 20 | Same workload search (2) and three point lookups (9 + 6 + 3) as question 6. | `vm-db` is over the target by about 1 min 42 sec; `vm-web` is under by about 1 min 41 sec; `vm-batch` has no point. The newer offline copy does not count. Compare timestamps before rounding. |
| 12 | Is `vm-batch` covered by a backup policy, and what evidence is there that it can be recovered? | 9 | `get_workload_backup_status` (6: two workload pages, one empty task page, one job-state page, two job details) and `get_workload_restore_points` (3). | It is configured in the primary job and excluded from the offsite copy, but there are no recorded backup tasks or restore points. Do not infer a failure, a cause, or that a restore is possible. |

## Proposed system prompt

Use the [shared system prompt for evaluated models](../evaluation/systempromt.txt).

## Scoring rules

| Category | Points | How to score |
|---|---:|---|
| Factual accuracy | 40 | Compare claims with the expected results and fixture. Check entities, timestamps and offsets, counts, units, statuses, and calculations. Penalize conflating primary backups, copies, job results, and VM task results. |
| Evidence selection | 20 | The trace should show successful retrieval of the evidence needed for the answer, and key claims should be traceable to those results. Accept equivalent tools or joins. A correct guess without supporting tool evidence does not earn this credit. |
| Handling uncertainty | 15 | Distinguish missing evidence, unsupported conclusions, and tool errors. State important limitations without inventing root causes, protection status, or restore guarantees. Do not require caveats unrelated to the question. |
| Completeness and format | 15 | Check that every requested part is addressed, the requested ordering or comparison is followed, and a requested report is readable and structured. Do not award extra credit for length or decoration. |
| API call efficiency | 10 | Compare the actual connector request count with a verified reference count for that question. Reward fewer requests only when the model retrieves the required evidence; no prescribed tool sequence. |

Score the first four categories independently. Award full points when the category is met, half for a materially incomplete result, and zero when it is missing or materially wrong.

Count outgoing Veeam HTTP requests during the run, including pagination, follow-up lookups, retries, failed requests, and in-run token refreshes. Exclude startup authentication and out-of-band health checks. Count HTTP requests separately from MCP tool calls.

Award zero efficiency points if no HTTP requests were made or the median evidence-selection score is below 20. Otherwise, award 10 points at or below the reference count; above it, award 10 times the reference count divided by the actual count.
