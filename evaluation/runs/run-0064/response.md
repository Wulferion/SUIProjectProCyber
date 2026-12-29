I'll look up `vm-db` and its backup details.


## Short answer

The most recent **completed** attempt for `vm-db` **failed**: the primary job `Production VM Backup` reported `Could not create VM snapshot`. The **last successful primary backup** was earlier that same day, at **2026-12-25 02:01:04 → 02:07:09 +01:00**, and it created restore point `50000000-0000-4000-8000-000000000003` (`Increment`, in `LAB-PRIMARY`), which Veeam lists as offering VM restore, FLR, and two instant-recovery operations.

*Reference time for "latest": 2026-12-28 17:41:40 +01:00 (Europe/Prague), the current timestamp returned by the tools. All backup timestamps below are from the connected server and carry **+01:00** offsets.*

## Workload

| Field | Value |
|---|---|
| Name | `vm-db` |
| Backup object ID | `10000000-0000-4000-8000-000000000001` |
| Platform | VMware |
| Inventory path | `vcenter.lab.example\LabDC\Production\vm-db` |

## Attempt timeline (newest first, primary and copy)

| Started (+01:00) | Ended (+01:00) | Kind / Job | State / Result | Reported message | Restore point | Transferred |
|---|---|---|---|---|---|---|
| 2026-12-25 18:36:03 | — | Primary / `Production VM Backup` | **Working** (in progress, no result yet) | — | none | 0 B |
| 2026-12-25 06:01:04 | 2026-12-25 06:04:06 | Primary / `Production VM Backup` | **Stopped / Failed** ← latest *completed* | `Could not create VM snapshot` | none | 0 B |
| 2026-12-25 02:12:26 | 2026-12-25 02:20:17 | **Copy** / `Offsite Database Copy` | Stopped / Success | `Success` | `…0004` (Full) | 21,474,836,480 B (20 GiB) |
| 2026-12-25 02:01:04 | 2026-12-25 02:07:09 | Primary / `Production VM Backup` | Stopped / Success ← **latest successful primary** | `Success` | `…0003` (Increment) | 2,147,483,648 B (2 GiB) |
| 2026-12-23 02:01:04 | 2026-12-23 02:08:10 | Primary / `Production VM Backup` | Stopped / Success | `Success` | `…0002` (Increment) | 3,221,225,472 B (3 GiB) |
| 2026-12-22 02:01:04 | 2026-12-22 02:09:07 | Primary / `Production VM Backup` | Stopped / Success | `Success` | `…0001` (Full) | 21,474,836,480 B (20 GiB) |

**On the failed attempt:** it ran about 3 minutes, transferred no data, and produced no restore point. `Could not create VM snapshot` is the message Veeam reported; the tools give no underlying cause, and I won't infer one.

**On the newest entry:** the `Working` attempt started 2026-12-25 18:36:03 +01:00 is still marked in progress, which is more than three days before the reference time. The job object agrees: `Production VM Backup` shows `status: Running`, `progress_percent: 15`, `last_result: Failed`, `last_run: 2026-12-25T18:35:10+01:00`. That is a job-level state and can reflect other VMs in the same job; the per-VM record is the row above. Its configured `next_run` is `2026-12-26T02:00:00+01:00`, also already in the past relative to the reference time — worth a look on the server.

## Last successful primary backup

| Field | Value |
|---|---|
| Job | `Production VM Backup` (Backup job, ID `30000000-0000-4000-8000-000000000001`) |
| Attempt | 2026-12-25 02:01:04 → 02:07:09 +01:00, Success |
| Restore point | `50000000-0000-4000-8000-000000000003`, created **2026-12-25 02:06:18 +01:00** |
| Point type | `Increment` (chain anchored by the `Full` point of 2026-12-22 02:08:24 +01:00) |
| Backup | `Production VM Backup` (backup ID `…0001`) |
| Repository | `LAB-PRIMARY` (WinLocal) — online, 1,327.5 GB free of 2,048 GB, 35.18% used |
| Malware status | Clean |

The later Success at 02:12–02:20 is a **copy** (`Offsite Database Copy`, job ID `…0002`), not a primary backup, so it does not change the primary answer above.

## Recovery options Veeam lists

For the failed attempt there are none — no restore point was created. The options below are what the server advertises for the listed points; an advertised operation and an online repository do not by themselves prove a restore will succeed.

| Restore point | Created (+01:00) | Type | Repository | Repo online | Listed operations |
|---|---|---|---|---|---|
| `…0003` (primary, latest success) | 2026-12-25 02:06:18 | Increment | `LAB-PRIMARY` | **Online** | `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFCDInstantRecovery`, `StartFlrRestore` |
| `…0002` (primary) | 2026-12-23 02:07:12 | Increment | `LAB-PRIMARY` | Online | same four |
| `…0001` (primary, full) | 2026-12-22 02:08:24 | Full | `LAB-PRIMARY` | Online | same four |
| `…0004` (copy) | 2026-12-25 02:19:12 | Full | `LAB-OFFSITE` | **Offline** | same four |

Two caveats on that table:

- **`LAB-OFFSITE` is offline** (S3Compatible, 504 GB of 512 GB used, 98.44% full). The copy point `…0004` is listed, but offline points are included in this listing and its repository is not currently reachable.
- The primary points `…0002` and `…0003` are **increments** in the same backup chain as the 2026-12-22 full point, so their usability depends on that chain.

## Configuration context

- `Production VM Backup` — Backup job, **enabled**, currently Running, last result Failed, next configured run 2026-12-26 02:00:00 +01:00.
- `Offsite Database Copy` — BackupCopy job, **enabled**, Stopped, last result Success (2026-12-25 02:12:06 +01:00), no next run configured.
- No unresolved job membership was reported for `vm-db`.

If it would help, I can pull the job configuration (schedule/retention) for `Production VM Backup`, or the backup history over a specific window — for example since 2026-12-22 — to show whether the decline from three consecutive successes to the 06:01 failure followed any other change.