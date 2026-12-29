I'll look up the workload first.


Found it. Now checking its policy configuration and evidence of recoverability.


Policy membership is confirmed, but there are no restore points. Let me check the attempt history and the job/repository state.


## Short answer

**Yes — `vm-batch` is covered by an enabled backup policy, but there is no evidence it can be recovered.** The workload has zero recorded restore points, and no backup or copy attempts are recorded for it at all.

## Policy coverage (current configuration)

`vm-batch` (VMware, `vcenter.lab.example\LabDC\Production`, inventory ID `vm-1203`, 40 GB) is an explicit include in the job:

| Item | Value |
|---|---|
| Job | **Production VM Backup** (`30000000-...-0001`), type Backup, enabled |
| Confirmed member | `vm-batch` listed in includes (with `vm-db`, `vm-web`); no exclusions |
| Schedule | Run automatically, daily at **02:00** local, every day |
| Retention | **14 days**, GFS disabled |
| Destination | **LAB-PRIMARY** (`40000000-...-0001`) |

There were no unresolved job selections reported — membership is confirmed from current configuration, not inferred from history.

## Evidence for recovery

Nothing supports recoverability:

- **Restore points: none.** `get_workload_restore_points` returned an empty list for `vm-batch`.
- **Attempt history: none.** `get_workload_backup_history` returned an empty list — no backup attempt, successful or failed, is recorded for this VM.
- **No successful primary backup or copy** is recorded for the workload, and there is no copy job in play for it (only the one primary Backup job appears).

Both searches completed without error and returned empty. Per the tool's scope, that means no matching records for this workload on the connected server — it does not prove no backup of this VM exists anywhere.

## Why this is not just "wait for the next run"

Job-level state is unhealthy and, importantly, stale relative to now:

| Field | Value |
|---|---|
| Reference time | 2026-12-28 20:14 +01:00 |
| Job status | **Running**, 15% progress |
| `last_result` | **Failed** |
| `last_run` | 2026-12-25 18:35:10 +01:00 |
| `next_run` | 2026-12-26 02:00:00 +01:00 (≈2.6 days in the past) |

Two caveats on that: job-level state reflects the whole job, which also contains `vm-db` and `vm-web` — it is not `vm-batch`-specific. And the reported `next_run` has already passed, so the schedule is not demonstrably producing runs. I can't tell from this data whether the Dec 25 session is still active or stuck, nor what it failed on — the task messages, if any, were not returned with these lookups.

## Repository status (context only)

`LAB-PRIMARY` is online and has room: 2048 GB capacity, 720.5 GB used (35.18%), 1327.5 GB free, `WinLocal`. That confirms the destination is available; it says nothing about whether a recoverable point exists. Online repository and advertised restore operations do not prove a restore would succeed.

## Bottom line

Policy coverage is solid; recoverability is unproven. If you want to dig further, the useful next steps would be the per-attempt details for the Dec 25 18:35 +01:00 session (job `30000000-...-0001`, session ID `70000000-...-0006`) and a check of whether `vm-web`/`vm-db` in the same job have restore points — if they do, the problem is specific to `vm-batch`; if they don't, it's job-wide.