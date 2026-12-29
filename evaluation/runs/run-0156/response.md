I'll start by getting the inventory: known workloads, repositories, and jobs.


Three known VMs and two repositories. Now the restore points for each VM, which carry repository status per point.


Reference time is 2026-12-26 02:08 +01:00, so the 24-hour cutoff is **2026-12-25 02:08 +01:00**. Let me check the VM with no points to describe its situation accurately.


## Answer

As of **2026-12-26 02:08 +01:00** (24-hour cutoff: **2026-12-25 02:08 +01:00**), exactly **one** known VM qualifies:

**vm-db** — its newest restore point on an online repository is **24 h 02 m old** (2 minutes past the cutoff).

| VM | Newest point on an **online** repository | Repository (online?) | Age at 02:08 +01:00 | >24 h old? |
|---|---|---|---|---|
| **vm-db** | 2026-12-25 02:06:18 +01:00 (Increment, primary backup) | LAB-PRIMARY (online) | **24 h 02 m** | **Yes** |
| vm-web | 2026-12-25 02:09:40 +01:00 (Full, primary backup) | LAB-PRIMARY (online) | 23 h 58 m | No — inside the window by 2 min |
| vm-batch | none | — | — | No point exists (separate list below) |

## VMs with no restore point

**vm-batch** — `get_workload_restore_points` returned an empty result. Its status shows `latest_attempt: null`, `latest_completed_attempt: null`, and no successful primary backup or copy. It is a member of the enabled job **Production VM Backup** (daily at 02:00, 14-day retention, target LAB-PRIMARY), which is currently **Running** and was last reported `` `Failed` `` with a run at 2026-12-25 18:35:10 +01:00 — an attempt still in progress at snapshot time, so no point has resulted from it yet.

## Points deliberately excluded from the calculation

- **vm-db, 2026-12-25 02:19:12 +01:00** (Full, from **Offsite Database Copy**): this is the newest point for vm-db overall, but it is on **LAB-OFFSITE**, and that point's own `repository_online` field is `false` (the repository list also shows LAB-OFFSITE offline, 98.44% used). Per the question, the snapshot's repository state governs, so this copy does not count toward the online-repository newest point. Note that counting it would have made vm-db 23 h 49 m old and it would *not* have qualified.
- **vm-db, 2026-12-23 02:07:12 +01:00** and **2026-12-22 02:08:24 +01:00**: older primary points on LAB-PRIMARY, superseded by the 2026-12-25 02:06:18 point.

## Caveats

- "Known VMs" here means the three workloads returned by the workload search on the connected server (vm-db, vm-web, vm-batch); this is not proof that no other workloads exist elsewhere.
- These are restore-point *records*, all with `malware_status: Clean`. Each advertises restore operations and all points on LAB-PRIMARY sit on a repository reported online, but neither of those proves a restore would succeed.
- Job-level state is not VM-level outcome: **Production VM Backup** shows status Running / last result Failed, which reflects the job (and other VMs in it), not vm-db's or vm-web's individual task outcomes.