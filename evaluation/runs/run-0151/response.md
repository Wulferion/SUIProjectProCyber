I'll start by gathering the environment snapshot: workloads, jobs, and repository states.


Reference time: **2026-12-26 02:08 +01:00** → the 24-hour cutoff is **2026-12-25 02:08 +01:00**. Note that `LAB-OFFSITE` is currently **offline** in this snapshot, so points there won't count. Now the restore points per VM:


Correction on my own arithmetic — let me recheck carefully and add context for the VM with no points.


## Answer: none of the known VMs qualify

At the reference time **2026-12-26 02:08:00 +01:00**, the 24-hour cutoff was **2026-12-25 02:08:00 +01:00**. Every VM either has a fresh restore point on the online repository or has no restore points at all.

**Known workloads and their newest restore point on an online repository** (only `LAB-PRIMARY` is online; `LAB-OFFSITE` reports `online: false`):

| VM | Newest point on an online repository | Repository | Age at 2026-12-26 02:08 +01:00 | > 24 h old? |
|---|---|---|---|---|
| vm-db | 2026-12-25 02:06:18 +01:00 (Increment, Production VM Backup) | LAB-PRIMARY (online) | 1 min 42 s | No |
| vm-web | 2026-12-25 02:09:40 +01:00 (Full, Production VM Backup) | LAB-PRIMARY (online) | 1 min 40 s *after* the reference time | No |
| vm-batch | — | — | — | — |

**VMs without any restore point (listed separately):**

| VM | Restore points | Notes |
|---|---|---|
| vm-batch | none | `get_workload_restore_points` returned an empty result. It is a member of the enabled job *Production VM Backup*, but the workload-level status shows no latest attempt, no completed attempt, no successful primary backup and no copy. |

**Two things worth flagging about the naive read of this data:**

- **vm-db has a *newer* point that is excluded by the online filter.** Its 2026-12-25 02:19:12 +01:00 Full is an **Offsite Database Copy** point on `LAB-OFFSITE`, which is offline (98.44% used, 8 GB free). That point is 11 min 12 s *after* the reference time and is a copy, not a primary. Had you ignored repository state you'd still get "no", but for the wrong reason — the newest *visible* point for vm-db is not on the online repo.
- **vm-web's single point post-dates the reference time** by about 1 min 40 s, so it is not "old" in any sense; it's newer than the snapshot reference. It also has only one restore point in total, on the primary repo.

**Job-level context (not a per-VM result):** *Production VM Backup* (VSphereBackup) shows status `Running`, last result `Failed` at 2026-12-25 18:35:10 +01:00, next run 2026-12-26 02:00:00 +01:00, 15% progress, targeting LAB-PRIMARY. That is job-level state and can reflect other VMs in the job; the per-VM task outcomes above are what I used for this answer. *Offsite Database Copy* last ran 2026-12-25 02:12:06 +01:00 with `Success` and is `Stopped`.

**Caveat:** `search_workloads` with an empty name returned three VMs on this connected server. That reflects what the tool returned, not proof that no other VMs exist elsewhere, and restore-point lists are as recorded — an advertised `StartEntireVmRestore` operation does not by itself prove a restore would succeed.