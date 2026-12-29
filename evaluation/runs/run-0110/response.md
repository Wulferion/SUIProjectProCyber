I'll check the repositories and their capacity/utilization, then look at the jobs and workloads tied to them.


Two repositories flagged. Let me get the job configuration details and find the workloads in those jobs.


Now let me verify at the workload level which VMs actually land on the offline repository.


Let me get the current in-progress failure details and the reference time.


## Answer

**One repository qualifies: `LAB-OFFSITE`** — it is both over 80% utilized (98.44%) and offline, with **8.0 GB free**. `LAB-PRIMARY` is healthy at 35.18% used with **1,327.5 GB free**, so it trips neither condition.

Reference time: **2026-12-28 18:20 +01:00** (17:20 UTC), user timezone Europe/Prague. All figures are as reported by the Veeam tools at that read.

### Repository status

| Repository | Type | Capacity | Used | Free | Utilization | Online | Flagged? |
|---|---|---|---|---|---|---|---|
| LAB-OFFSITE | S3Compatible | 512.0 GB | 504.0 GB | **8.0 GB** | **98.44%** | **No** | ✅ Over 80% **and** offline |
| LAB-PRIMARY | WinLocal | 2048.0 GB | 720.5 GB | 1,327.5 GB | 35.18% | Yes | ❌ No |

`LAB-OFFSITE` also appears in the infrastructure health summary's `offline_repositories` list.

### Jobs that depend on LAB-OFFSITE

| Job | Type | Config state | Runtime state | Last run | Next run |
|---|---|---|---|---|---|
| **Offsite Database Copy** (`...0002`) | BackupCopy | Enabled; schedule "Immediate / Continuous"; retention 7 restore points | Stopped, last result **Success**, 100% | 2026-12-25 02:12:06 +01:00 | **null (none scheduled)** |
| Production VM Backup (`...0001`) | Backup (primary) | Enabled; daily 02:00; retention 14 days | Running, last result Failed, 15% | 2026-12-25 18:35:10 +01:00 | 2026-12-26 02:00:00 +01:00 (also in the past) |

Only the **copy** job writes to `LAB-OFFSITE`. `Production VM Backup` targets `LAB-PRIMARY`, so its destination is not capacity- or availability-affected. Note that the copy job is configured as *Continuous* and enabled, yet reports `next_run: null` and its last run is ~3 days before the reference time — the tools show no newer copy, and I can't tell from this data why nothing is scheduled.

### Workloads that could be affected

The copy job's source is the whole `Production VM Backup` job, with two explicit exclusions:

| Workload | In copy job? | Copy points on LAB-OFFSITE | Primary points on LAB-PRIMARY | Impact |
|---|---|---|---|---|
| **vm-db** | Yes (via source job) | 1 point: 2026-12-25 02:19:12 +01:00, Full — `repository_online: false` | 3 points: 2026-12-25 02:06 (Incr), 2026-12-23 02:07 (Incr), 2026-12-22 02:08 (Full) — all online | **Affected.** Its newest recovery point exists only on the offline repo |
| vm-web | **Excluded** by copy job | None | 1 point: 2026-12-25 (RP `...0005`) | Not affected by LAB-OFFSITE |
| vm-batch | **Excluded** by copy job | None | None recorded | Not affected by LAB-OFFSITE; also has no backup attempts recorded at all |

So despite the job name, **vm-db is the only workload whose data sits on LAB-OFFSITE** — the two other production VMs are excluded from the copy.

### Free space and capacity context

- **LAB-OFFSITE: 8.0 GB free** (98.44% of 512 GB used).
- The last successful vm-db copy (2026-12-25 02:12–02:20 +01:00) transferred **20 GiB (21,474,836,480 bytes)**. That is larger than the 8.0 GB remaining, so headroom is well below the size of the last copy transfer. Transferred bytes are not the same as net space added, so treat this as a capacity observation rather than a stated cause of anything.
- Retention is configured for 7 restore points on the copy job, but only **1** copy restore point is recorded for vm-db.

### Caveats

- Restore points on `LAB-OFFSITE` advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFlrRestore`, etc., but the repository is offline — **an advertised operation does not mean a restore would succeed**, and the online-repository field contradicts the offline state for that point.
- The current `Production VM Backup` failure message reported by Veeam is **"Could not create VM snapshot"** (attempt 2026-12-25 06:01–06:04 +01:00, failed, 0 bytes transferred). That is a task message, not a repository message, and I am not attributing a cause to it.
- `Production VM Backup` shows status **Running at 15%** with an attempt (`...0007`) started 2026-12-25 18:36:03 +01:00 and no end time — three days before the reference time, with no further progress reported. I'm flagging the stale-looking state rather than diagnosing it.