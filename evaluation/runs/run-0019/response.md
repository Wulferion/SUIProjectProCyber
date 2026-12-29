I'll look up the backup policy configuration for `vm-db`.


## Answer

`vm-db` is covered by two enabled jobs, and **neither has GFS long-term retention enabled** — there is no weekly, monthly, or yearly archival retention configured for this workload.

### Production VM Backup (primary backup)
| Setting | Value |
|---|---|
| Job ID | `30000000-0000-4000-8000-000000000001` |
| Type / state | Backup, enabled |
| Schedule | Runs automatically, daily at **02:00 local time**, all seven days (everyday) |
| Short-term retention | **14 days** (retention type: Days) |
| GFS | **Disabled** — weekly (Sunday, 1 week), monthly (First, 2 months), yearly (January, 1 year) are all switched off |
| Destination | `LAB-PRIMARY` (`40000000-0000-4000-8000-000000000001`) |

### Offsite Database Copy (backup copy, not a primary)
| Setting | Value |
|---|---|
| Job ID | `30000000-0000-4000-8000-000000000002` |
| Type / state | BackupCopy, enabled |
| Schedule | Immediate / continuous (no fixed time slot; next run not scheduled) |
| Short-term retention | **7 restore points** (retention type: RestorePoints) |
| GFS | **Disabled** (`readEntireRestorePoint`: false) |
| Destination | `LAB-OFFSITE` (`40000000-0000-4000-8000-000000000002`) |

Both jobs report no unresolved job selections (`unknown_membership_jobs` is empty), so the membership above is based on current configuration rather than history.

### Worth flagging (context from the same lookups)
- The `Production VM Backup` job's runtime state is **Running** (15% progress, last run started `2026-12-25T18:35:10+01:00`), and its last completed result is **Failed**. The workload-level attempt detail reports that failure (`2026-12-25T06:01:04` → `06:04:06 +01:00`, result Failed, message as reported: "Could not create VM snapshot"). A separate attempt is in progress at `2026-12-25T18:36:03+01:00` with state "Working" and no result yet — not a completed outcome.
- Latest *successful* primary backup for `vm-db` was `2026-12-25T02:01:04` → `02:07:09 +01:00`, producing restore point `50000000-0000-4000-8000-000000000003`.
- Because GFS is off on both jobs, retention here is purely short-term (14 days primary / 7 points on the copy). If you expected long-term monthly or yearly points, that configuration does not exist on this workload's jobs — you'd need to confirm whether your GFS expectation was meant for a different workload or job.