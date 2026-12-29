I'll look up `vm-db` first.


Found it. Now let me check its policy, status, restore points, and history.


The copy point's repository reports offline. Let me check repository state.


## Short answer

**Yes in configuration — one primary and one copy — but the redundancy is not currently usable.** The only secondary copy sits on a repository that is reported offline and 98.44% full, and the primary itself has had no new restore point since 25 Dec 02:06 (+01:00) because the 06:01 attempt failed and the 18:36 attempt is still running.

## The two jobs covering `vm-db`

| | Primary | Secondary (copy) |
|---|---|---|
| Job | **Production VM Backup** (`30000000-…-0001`), type Backup | **Offsite Database Copy** (`30000000-…-0002`), type BackupCopy |
| State | Enabled; status *Running*, progress 15%, `last_result: Failed` (last run 2026-12-25 18:35:10 +01:00) | Enabled; status *Stopped*, `last_result: Success` (last run 2026-12-25 02:12:06 +01:00) |
| Schedule | Daily at 02:00 local, every day; next run 2026-12-26 02:00 +01:00 | Immediate, continuous (`next_run: null`) |
| Retention | **Days, quantity 14** | **RestorePoints, quantity 7** |
| GFS / long-term | Disabled | Disabled (`readEntireRestorePoint: false`) |
| Repository | **LAB-PRIMARY** (WinLocal) — online, 35.18% used (1327.5 GB free of 2048 GB) | **LAB-OFFSITE** (S3Compatible) — **offline**, 98.44% used (8 GB free of 512 GB) |

The copy job's source is the *Production VM Backup* job. Its exclusions list `vm-web` and `vm-batch` only, so `vm-db` is inside the copied set (`unknown_membership_jobs` is empty for both, so there are no unresolved selections).

## Restore points on record

Reference: the newest data returned, with newest activity at 2026-12-25 18:36:03 +01:00.

| Creation time | Type | Job / kind | Repository | Repo online |
|---|---|---|---|---|
| 2026-12-25 02:19:12 +01:00 | Full | Offsite Database Copy (copy) | LAB-OFFSITE | **No** |
| 2026-12-25 02:06:18 +01:00 | Increment | Production VM Backup (primary) | LAB-PRIMARY | Yes |
| 2026-12-23 02:07:12 +01:00 | Increment | Production VM Backup (primary) | LAB-PRIMARY | Yes |
| 2026-12-22 02:08:24 +01:00 | Full | Production VM Backup (primary) | LAB-PRIMARY | Yes |

All four are recorded as `malware_status: Clean` and advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFCDInstantRecovery`, `StartFlrRestore`. Advertised operations do not confirm a restore will succeed.

## Attempts behind those points

| Start (offset +01:00) | Job | State / result | Message | Restore point |
|---|---|---|---|---|
| 2026-12-25 18:36:03 | Production VM Backup | **Working** (in progress, no result) | — | none |
| 2026-12-25 06:01:04 → 06:04:06 | Production VM Backup | Stopped / **Failed** | "Could not create VM snapshot" | none |
| 2026-12-25 02:12:26 → 02:20:17 | Offsite Database Copy | Stopped / Success | Success | 50000000-…-0004 (copy) |
| 2026-12-25 02:01:04 → 02:07:09 | Production VM Backup | Stopped / Success | Success | 50000000-…-0003 (primary) |
| 2026-12-23 02:01:04 → 02:08:10 | Production VM Backup | Stopped / Success | Success | 50000000-…-0002 |
| 2026-12-22 02:01:04 → 02:09:07 | Production VM Backup | Stopped / Success | Success | 50000000-…-0001 |

## Caveats worth acting on

- **The secondary is not a working fallback right now.** LAB-OFFSITE is reported offline with 8 GB free, and the single copy point is recorded against it with `repository_online: false`. The copy job's own `last_result: Success` (02:12) reflects job-level state and does not override the repository's current offline status.
- **Copy depth is far below its policy.** Retention is 7 restore points but only **1** copy point exists, created 2026-12-25 02:19:12 +01:00. The primary holds 3 points against a 14-day policy (window 2026-12-22 → 2026-12-25).
- **The copy ended up on a point after an incremental, not after the full.** The 02:12–02:20 copy run followed the 02:06 incremental, and the resulting copy point is recorded as type **Full** while transferring 21,474,836,480 bytes (20 GiB) versus 2,147,483,648 bytes (2 GiB) for the source incremental. Worth verifying with Veeam directly; I'm not attributing a cause from these fields alone.
- **No long-term (GFS) retention anywhere**, so both jobs give only short rolling history.
- The 06:04 failure message is what Veeam reported; the underlying snapshot cause is not established by the tool output.