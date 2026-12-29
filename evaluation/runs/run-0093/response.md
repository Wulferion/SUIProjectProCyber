I'll look up `vm-db` and gather its job, policy, restore-point, and history details.


Now let me check the repositories and the history of the copy job.


## Short answer

Yes — `vm-db` has a configured primary backup **and** a secondary (backup-copy) job pointing at a different repository, so redundancy is designed in. But as of the connected server's data, only **one** copy restore point actually exists, and its repository is **offline and 98.44% full**, so the redundancy is currently nominal rather than real protection: the current effective history is 3 primary points on one repository plus 1 copy point on an unavailable repository.

## Jobs

| Role | Job | Type | Enabled | Schedule | Retention | Repository |
|---|---|---|---|---|---|---|
| Primary | Production VM Backup (`30000000-…-0001`) | Backup | Yes | Daily 02:00, every day | 14 days (GFS disabled) | LAB-PRIMARY (`40000000-…-0001`) |
| Secondary | Offsite Database Copy (`30000000-…-0002`) | BackupCopy | Yes | Immediate / continuous | **7 restore points** (GFS disabled) | LAB-OFFSITE (`40000000-…-0002`) |

Note the retention models differ: the primary is time-based (14 days), the copy is count-based (7 restore points).

## Repositories

| Repository | Type | Capacity | Used / Free | Online |
|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | 2048 GB | 720.5 GB / 1327.5 GB (35.18%) | **Yes** |
| LAB-OFFSITE | S3Compatible | 512 GB | 504 GB / 8 GB (98.44%) | **No** |

## Restore points on record (newest first)

| Created (local, +01:00) | Type | Kind | Job | Repository | Repo online |
|---|---|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Copy | Offsite Database Copy | LAB-OFFSITE | **false** |
| 2026-12-25 02:06:18 | Increment | Primary | Production VM Backup | LAB-PRIMARY | true |
| 2026-12-23 02:07:12 | Increment | Primary | Production VM Backup | LAB-PRIMARY | true |
| 2026-12-22 02:08:24 | Full | Primary | Production VM Backup | LAB-PRIMARY | true |

All four are reported malware status Clean. The copy point is listed as a Full even though the primary point written minutes earlier is an Increment — that difference is as reported by the tool.

## Gaps worth knowing

- **Copy coverage is one point only.** The 12-22 Full and 12-23 Increment primaries have no corresponding copy points on the connected server, even though the copy job is configured as continuous (Immediate). Only the 12-25 cycle reached LAB-OFFSITE.
- **The copy destination is not currently usable.** LAB-OFFSITE reports `online: false` with 8 GB free. The copy point still advertises `StartEntireVmRestore`, instant recovery and FLR operations, but an advertised operation plus an offline repository does not establish that a restore would succeed — that needs verifying against the repository once it is back online.
- **Latest primary activity is not healthy.** Most recent completed attempt: Failed, "Could not create VM snapshot", 2026-12-25 06:01:04 → 06:04:06 (+01:00), 0 bytes transferred, no restore point created. An attempt for the same job/VM is Working since 2026-12-25 18:36:03 (+01:00). So the newest primary restore point remains the 12-25 02:06 Increment. (Per the tool output, task messages describe what Veeam reported; the cause of the snapshot failure isn't established here.)
- Job-level state shows Production VM Backup as Running with last result Failed and next run 2026-12-26 02:00 (+01:00); the Offsite Database Copy job is Stopped at 100% with last result Success at 2026-12-25 02:12:06 (+01:00) — "stopped" here does not mean disabled, it is enabled with a continuous trigger.

Recommendation: treat `vm-db` as currently single-repository protected until LAB-OFFSITE is back online and a current copy point exists for the 12-25 primary, and address the offsite repository's 98.44% utilization (7 store-based retention × current VM size looks tight against 512 GB).