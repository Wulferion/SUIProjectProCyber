I'll start by listing the backup repositories and checking infrastructure health.
One repository is flagged. Let me map it to jobs and workloads.
Let me examine the offsite copy job and the affected workloads.
## Answer: one repository is flagged — **LAB-OFFSITE**

| Repository | Type | Capacity | Free | Used | Utilization | Online |
|---|---|---|---|---|---|---|
| **LAB-OFFSITE** | S3Compatible | 512 GB | **8 GB** | 504 GB | **98.44%** | **Offline** |
| LAB-PRIMARY | WinLocal | 2048 GB | 1327.5 GB | 720.5 GB | 35.18% | Online |

**LAB-OFFSITE breaches both criteria** — it is both over 80% utilized and offline. LAB-PRIMARY is clear on both counts (35.18%, online), so no capacity concern on the primary side.

**Free space remaining:** 8 GB on LAB-OFFSITE; 1327.5 GB on LAB-PRIMARY (1335.5 GB total free across both).

## Jobs and workloads affected

| Job | Type | Target repository | State | Last result | Next run |
|---|---|---|---|---|---|
| **Offsite Database Copy** | BackupCopy | **LAB-OFFSITE** | Stopped | Success (2026-12-25 02:12:06 +01:00) | **none scheduled** |
| Production VM Backup | VSphereBackup | LAB-PRIMARY | Running (15%) | Failed (2026-12-25 18:35:10 +01:00) | 2026-12-26 02:00 +01:00 |

The affected workload is **vm-db only**. The copy job sources from "Production VM Backup" but explicitly excludes vm-web (20 GB) and vm-batch (40 GB), so only vm-db has restore points on LAB-OFFSITE.

**Restore exposure on vm-db:**
- Newest offsite point: **2026-12-25 02:19:12 +01:00** (Full) — on an offline repository
- Newest primary point: 2026-12-25 02:06:18 +01:00 (Increment) — on the healthy repository
- vm-web and vm-batch have **no offsite copy at all**, so they have no second copy anywhere

Two things worth your attention:

1. **The offsite copy cannot realistically run again as configured.** The last successful copy transferred 21,474,836,480 bytes (~20 GiB) and produced one restore point — larger than the 8 GB currently free. Retention is set to 7 restore points, which at that size would need roughly 140 GB. I'm reporting the arithmetic, not a diagnosis of why the repository went offline; the tools don't say.

2. **The "Success" on Offsite Database Copy is stale, not current.** Its `last_result` reflects the 2026-12-25 run, and `next_run` is null because the schedule is set to Immediate/Continuous rather than timed — so no new copy is queued to fail. The offsite point is now the stale one, not the primary.

## Separately: a primary-backup failure unrelated to repository state

"Production VM Backup" shows `last_result: Failed`, and vm-db's latest *completed* attempt failed at 2026-12-25 06:04:06 +01:00 with the Veeam message **"Could not create VM snapshot"** (state Stopped, no restore point, 0 bytes transferred). That ran against LAB-PRIMARY, which is online at 35.18% — so this is **not** explained by the capacity or availability problem above. Veeam did not give a root cause, and I won't invent one.

A run is currently in progress (job at 15%; vm-db attempt `80000000-...-0007` state `Working`, started 2026-12-25 18:36:03 +01:00, no result yet). If that attempt also fails on snapshot creation, vm-db's only usable restore point stays at 2026-12-25 02:06 on LAB-PRIMARY — with its offsite duplicate unreachable.

One caveat on recoverability: vm-db's offsite restore point advertises full-VM, FCD/ViVM instant-recovery and FLR operations, but the repository is offline and the listing tool notes that advertised operations do not prove a restore will succeed. I have not verified that any of those operations would actually complete.

**To act on this you'd want to** bring LAB-OFFSITE back online and confirm what is consuming the 504 GB before re-enabling the copy — and decide whether vm-web and vm-batch should get offsite coverage. Want me to check the current run's outcome once it finishes?