I'll look up `vm-db`'s backup history, restore points, policy, and status.


Now the policy, restore points, and job configuration details.


Let me check the backup history and repository states for context.


## Answer

Yes — `vm-db` is covered by two enabled jobs: a **primary** backup and an **offsite copy of that backup**. However, the redundancy is thin: only **one** copy restore point exists offsite, on a repository that is currently **offline and 98% full**, and it is older than the most recent primary activity.

## The two jobs

| | Primary | Secondary (copy) |
|---|---|---|
| Job | `Production VM Backup` (Backup) | `Offsite Database Copy` (BackupCopy) |
| Job ID | `30000000-…-0001` | `30000000-…-0002` |
| Enabled | Yes | Yes |
| Repository | `LAB-PRIMARY` (WinLocal) | `LAB-OFFSITE` (S3Compatible) |
| Retention | 14 **days** | 7 **restore points** |
| GFS | Disabled (weekly/monthly/yearly all off) | Disabled |
| Schedule | Daily at 02:00 local, all 7 days | Immediate / Continuous, no next run scheduled |
| Job state | **Running** (15%), last_result Failed | Stopped, last result Success (100%) |

The copy job is scoped to the primary job as its source (not independently selected VMs), with `vm-web` and `vm-batch` explicitly excluded — so it copies **only** `vm-db` (transaction-log copy disabled).

## Restore points as recorded

| Point ID | Created | Type | Job | Repository | Repo online |
|---|---|---|---|---|---|
| `50000000-…-0004` | 2026-12-25 02:19:12 +01:00 | Full | Offsite Database Copy (copy) | LAB-OFFSITE | **No** |
| `50000000-…-0003` | 2026-12-25 02:06:18 +01:00 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| `50000000-…-0002` | 2026-12-23 02:07:12 +01:00 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| `50000000-…-0001` | 2026-12-22 02:08:24 +01:00 | Full | Production VM Backup | LAB-PRIMARY | Yes |

All four points report `malware_status: Clean` and advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFCDInstantRecovery`, `StartFlrRestore` — but those are advertised operations, not proof a restore will succeed. The single copy point sits on a repository reported **offline** (8 GB free of 512 GB, 98.44% used), so I would treat that offsite copy as unverified until the repository is back online. The three primary points are on an online repository (1327.5 GB free, 35.18% used).

## Attempts behind those points

- **Primary, in progress:** started 2026-12-25 18:36:03 +01:00, state `Working`, no end time, 0 bytes transferred, no restore point yet.
- **Primary, failed:** 2026-12-25 06:01:04 → 06:04:06 +01:00, `Failed`, message as Veeam reported it: *"Could not create VM snapshot"*. No restore point created.
- **Copy, successful:** 2026-12-25 02:12:26 → 02:20:17 +01:00, `Success`, produced the one copy point.
- **Primary, successful:** 02:01:04 → 02:07:09 +01:00 (25 Dec), plus 23 Dec and 22 Dec runs.

## Caveats worth noting

1. **Coverage is one-deep offsite.** The copy job allows 7 restore points, but only 1 copy point exists, and it corresponds to the 2026-12-25 02:00 primary run. Nothing created after that is copied — including the failed 06:01 attempt and the run in progress now. The 22 Dec and 23 Dec primary points have no offsite counterpart.
2. **Retention policies are not equivalent.** 14 days at the primary versus 7 restore points offsite means the offsite chain will always be shallower than the primary chain; the two are not symmetric copies.
3. **The offsite copy cannot be confirmed usable now**, because `LAB-OFFSITE` is offline and nearly full.
4. **Latest primary success is from 2026-12-25 02:07 +01:00**; the most recent completed primary attempt failed at snapshot creation, and the current attempt is still running. The failure message is what Veeam reported — I can't tell you the underlying cause from this data.

Nothing in the tool results was missing or errored; membership was resolved with no `unknown_membership_jobs`.