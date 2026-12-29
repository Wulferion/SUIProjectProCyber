I'll look up `vm-db` and its backup configuration.


Two jobs cover `vm-db`: a primary backup job and a backup copy job. Let me pull the job details, repositories, and history.


Let me check the attempt history to confirm what actually succeeded and when.


## Short answer

**Yes — `vm-db` is covered by two jobs that give it a primary backup plus a secondary copy, but the redundancy is thinner than the configuration suggests.** Only one restore point has a copy, and that copy sits on a repository that is currently **offline** and **98.44% full**.

## Configuration vs. current state

| | Primary | Secondary |
|---|---|---|
| Job | Production VM Backup (`30000000-…-0001`) | Offsite Database Copy (`30000000-…-0002`) |
| Job type | Backup | BackupCopy |
| Enabled | Yes | Yes |
| Repository | LAB-PRIMARY (WinLocal) | LAB-OFFSITE (S3Compatible) |
| Retention | **14 days** (type: Days), GFS disabled | **7 restore points** (type: RestorePoints), GFS disabled |
| Schedule | Daily, 02:00, every day, run automatically | Immediate / Continuous |
| Next run | 2026-12-26 02:00 +01:00 | *(none reported)* |
| Repository state | Online — 720.5 of 2048 GB used, 1327.5 GB free (35.18%) | **Offline** — 504 of 512 GB used, 8 GB free (98.44%) |

The copy job takes **Production VM Backup** as its source and excludes `vm-web` and `vm-batch`, so on current configuration `vm-db` is its only included workload. `vm-db` also shares the primary job with those two VMs.

## Restore points recorded for `vm-db`

| Created | Type | Job | Repository | Repo online |
|---|---|---|---|---|
| 2026-12-22 02:08:24 +01:00 | Full | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-23 02:07:12 +01:00 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-25 02:06:18 +01:00 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-25 02:19:12 +01:00 | Full | Offsite Database Copy | LAB-OFFSITE | **No** |

So the primary chain has 3 points; the copy has 1. The 02:06 primary point and the 02:19 copy point correspond to the same generation — the copy job's successful run (02:12:26–02:20:17 +01:00, 20 GiB transferred) followed the primary's successful run (02:01:04–02:07:09 +01:00). The copy job is configured to keep 7 restore points but only one copy point exists for `vm-db` at this time.

## Things worth flagging

- **Latest primary attempt is in progress, and the last completed one failed.** The Production VM Backup job status is *Running* (15%), but its `last_result` is **Failed**. The newest completed `vm-db` task, 2026-12-25 06:01:04 +01:00, ended **Failed** with the Veeam message *"Could not create VM snapshot"* (0 bytes transferred, no restore point). A further attempt is working since 2026-12-25 18:36:03 +01:00. The tool does not establish the cause of the snapshot failure.
- **The secondary copy is not currently usable for restore.** LAB-OFFSITE is reported offline, and the copy restore point carries `repository_online: false`. Veeam advertises instant-recovery and file-level restore operations on that point, but advertised operations plus a recorded point do not prove a restore would succeed — especially with the repository offline and only 8 GB free.
- **No copy exists for the 2026-12-22 or 2026-12-23 primary points**, based on the restore points recorded for this workload.
- The copy job is enabled with an Immediate/Continuous schedule yet shows status *Stopped* (last result Success) and no `next_run`; a stopped job is not necessarily disabled.

If you want, I can check whether other workloads in the offsite job are consuming the remaining 8 GB on LAB-OFFSITE, or look at the full attempt history for the primary job over a specific time window.