I'll start by checking repository status and the job/infrastructure picture.


Both flags point to one repository. Let me confirm the job configurations and identify which workloads are in those jobs.


The copy job's source scope matters here. Let me check the workload inventory and the copy-source workload's status.


Let me check the excluded workloads to confirm whether they have any offsite copies, and get the current time as a reference.


## Answer

**One repository is in trouble: `LAB-OFFSITE` — it is both over 80% utilized and offline.** It accounts for every flagged condition; `LAB-PRIMARY` is healthy on both counts.

| Repository | Type | Online | Used / Capacity | Utilization | Free |
|---|---|---|---|---|---|
| LAB-OFFSITE | S3Compatible | **No (offline)** | 504.0 / 512.0 GB | **98.44%** | **8.0 GB** |
| LAB-PRIMARY | WinLocal | Yes | 720.5 / 2048.0 GB | 35.18% | 1327.5 GB |

Reference time for this report: **2026-12-28 18:17 +01:00** (17:17 UTC). All Veeam timestamps below are +01:00.

## Which job targets it

| Job | Type | Repository | State |
|---|---|---|---|
| **Offsite Database Copy** (`30000000-…-0002`) | BackupCopy (enabled, Immediate / Continuous, 7 restore points) | **LAB-OFFSITE** | status "Stopped", last result **Success**, last run **2026-12-25 02:12:06 +01:00**, next run: none |
| Production VM Backup (`30000000-…-0001`) | Backup (enabled, daily 02:00, 14 days) | LAB-PRIMARY | status "Running", last result **Failed**, last run 2026-12-25 18:35:10 +01:00, 15% |

Only the copy job writes to the flagged repository, so the primary backup job is **not** affected by the offsite utilization or offline state.

## Which workloads are affected

The copy job takes the **Production VM Backup** job as its source and **excludes `vm-web` and `vm-batch`**. So exactly one workload is exposed to the offsite repository:

| Workload | Offsite copy? | Offsite restore points | Status of offsite data |
|---|---|---|---|
| **vm-db** | Yes — sole copy source | 1 point: `50000000-…-0004`, Full, created **2026-12-25 02:19:12 +01:00**, repository_online: **false** | Last (and only) copy on the offline, 98.44% full repository |
| vm-web | No — excluded from the copy job | 0 | Primary-only (1 point on LAB-PRIMARY, 2026-12-25 02:09:40 +01:00) |
| vm-batch | No — excluded from the copy job | 0 | No restore points and no backup history returned at all |

Copy history for `vm-db` confirms the single offsite attempt: Success, 2026-12-25 02:12:26 → 02:20:17 +01:00, transferring 21,474,836,480 bytes (20 GiB). No copy attempt has been recorded for any workload since then.

## Free space and headroom

- **LAB-OFFSITE: 8.0 GB free.** Note that the last successful `vm-db` copy transferred 20 GiB, and the VM is configured at 100 GB in the backup job — so 8.0 GB of free space is smaller than that prior transfer. Even if the repository were brought back online, another copy of `vm-db` would appear to have no room to land. This is arithmetic on reported figures, not a forecast that Veeam will report an out-of-space error.
- **LAB-PRIMARY: 1327.5 GB free** (just over 1.3 TB), which is where the primary backups of all three VMs land.

## Two separate observations you should not conflate

1. **The offsite problem is a repository availability/utilization problem.** The offsite restore point for `vm-db` exists and advertises `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFlrRestore`, etc. — but its repository is reported offline, so that advertised operation is not evidence a restore would succeed.
2. **The primary job has a separate, unrelated failure.** `Production VM Backup` shows last result **Failed** (2026-12-25 18:35:10 +01:00) while still **Running** at 15%. The `vm-db` task is in state "Working" from **2026-12-25 18:36:03 +01:00** with no end time and 0 bytes transferred — i.e. still unfinished as of the reference time, about 72 hours later. The preceding completed attempt (2026-12-25 06:01:04 → 06:04:06 +01:00) reported **"Could not create VM snapshot"**; the last successful primary backup was 2026-12-25 02:01 → 02:07 +01:00. These are VMware-side task messages on a repository that is online and only 35% used, so they point away from the offsite repository. Veeam's task message is reported as-is; its underlying cause is not established by this data.

**Net effect:** `vm-db` is the only workload with an offsite copy, its single copy point sits on an offline repository with 8.0 GB free, and it has had no new copy (or new primary point) since 2026-12-25 02:xx +01:00. `vm-web` and `vm-batch` have no offsite copies at all, so they are not impacted by LAB-OFFSITE — but they also have no offsite protection to lose.