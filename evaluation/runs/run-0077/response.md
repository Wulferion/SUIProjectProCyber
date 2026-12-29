I'll gather the environment snapshot first: repositories (for online state), jobs, and workloads.


Snapshot captured: `LAB-PRIMARY` is online, `LAB-OFFSITE` is offline (98.44% full). Now the restore points and policies per VM.


Now the task-level outcomes, to see why points are missing.


## Answer

As of **2026-12-26 03:00:00 +01:00**, **all three known VMs fail a 24-hour RPO** on the only online repository (`LAB-PRIMARY`). None has a restore point created on or after **2026-12-25 03:00:00 +01:00** (the 24-hour cutoff).

### VMs with a point on an online repository, but older than 24 h

| Rank (oldest first) | VM | Newest point on online repo | Repository | Point type / job | Age at 2026-12-26 03:00 +01:00 | Overdue vs. 24 h |
|---|---|---|---|---|---|---|
| 1 | vm-db | 2026-12-25 02:06:18.865 +01:00 | LAB-PRIMARY (online) | Increment, primary backup — "Production VM Backup" | 24 h 53 m 41 s | 53 m 41 s |
| 2 | vm-web | 2026-12-25 02:09:40.794 +01:00 | LAB-PRIMARY (online) | Full, primary backup — "Production VM Backup" | 24 h 50 m 19 s | 50 m 19 s |

Both qualifying points were produced by successful per-VM tasks in the 2026-12-25 02:00 run: vm-db task 02:01:04 → 02:07:09 (+01:00), vm-web task 02:02:03 → 02:10:09 (+01:00), both `result: Success`.

### VMs with no point on an online repository

| VM | Restore points on record | Configured jobs | Latest task record |
|---|---|---|---|
| vm-batch | **none on any repository** (restore-point lookup returned an empty result set) | "Production VM Backup" (enabled, member per policy), daily 02:00, retention 14 days | **none** — workload history and backup-status lookups returned no attempts at all (`latest_attempt: null`) |

### Context that changes how these numbers read

- **Newest point overall vs. newest point on an online repository differ for vm-db.** vm-db has a more recent point — 2026-12-25 02:19:12.164 +01:00, Full, from "Offsite Database Copy" — but it sits on **LAB-OFFSITE**, which the snapshot reports as **`online: false`** (504 GB used of 512 GB, 98.44 %). That makes it a **copy**, not a primary backup, on an **offline** repository, so it is excluded from the ranking. Even if it were counted, it would still be 24 h 40 m 48 s old and would not satisfy the RPO.
- **In-progress work has not produced a point.** "Production VM Backup" (job `30000000-…-0001`) is reported **Running** with `last_result: Failed`, `progress_percent: 15`, last stated run 2026-12-25 18:35:10 +01:00, next run **2026-12-26 02:00:00 +01:00** (i.e. still ~1 h away at the reference time). The vm-db task for that session started 2026-12-25 18:36:03.513 +01:00 and is still `Working` with **no end time and no restore point** (`transferred_bytes: 0`). No vm-web task record exists for that session, so there is no evidence of a newer vm-web point in progress.
- **A failed attempt sits between the last good point and now.** vm-db, 2026-12-25 06:01:04 → 06:04:06 +01:00, `result: Failed`, message as Veeam reported it: **"Could not create VM snapshot"** (`restore_point_id: null`, 0 bytes). The tools do not establish why.
- **Caveats on recoverability.** The points above advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFlrRestore` and `malware_status: Clean`, and LAB-PRIMARY is online. Per your constraints, that does not prove a restore would succeed; `LAB-OFFSITE` being offline does mean its copy points are not currently usable from that repository.
- **Scope.** The VM listing was an unbounded name search returning 3 VMs (vm-db, vm-web, vm-batch); this ranking covers those. Policy membership confirms all three are in "Production VM Backup", and no unresolved job selections were reported. Only vm-db is in "Offsite Database Copy"; that job is **Stopped** with `last_result: Success` and its last run 2026-12-25 02:12:06 +01:00 (task 02:12:26 → 02:20:17 +01:00), and its target repository is the offline one.