I'll look up `vm-db` on the connected server.


Found it. Now pulling its history, restore points, and status.


The history shows a currently running attempt plus the copy point sitting on an offline repository, so let me check repository state and policy.


## Latest completed attempt — failed

The most recent *completed* attempt for `vm-db` (VMware, `vcenter.lab.example\LabDC\Production\vm-db`) was a **failed primary backup**:

| Field | Value |
|---|---|
| Result | **Failed** — `Could not create VM snapshot` |
| Job | Production VM Backup (`...0001`, type Backup) |
| Started | 2026-12-25 06:01:04 +01:00 |
| Ended | 2026-12-25 06:04:06 +01:00 (≈3 min) |
| Data transferred | 0 bytes |
| Restore point created | None (`restore_point_id: null`) |

The message is Veeam's task-level report; the tool data does not establish why the snapshot failed.

Note there is also an attempt **still in progress**, not completed: started 2026-12-25 18:36:03 +01:00, state `Working`, no result or end time yet, 0 bytes transferred. At the job level, Production VM Backup is `Running` at 15% with `last_result: Failed` (last run 18:35:10 +01:00, next scheduled 2026-12-26 02:00:00 +01:00) — job-level state can reflect other VMs in the job, so it isn't a verdict on `vm-db` alone.

## Last successful primary backup

| Field | Value |
|---|---|
| Result | **Success** |
| Window | 2026-12-25 02:01:04 → 02:07:09 +01:00 |
| Job | Production VM Backup (primary) |
| Restore point | `50000000-...-000000000003`, **Increment**, created 2026-12-25 02:06:18.865 +01:00 |
| Repository | LAB-PRIMARY (WinLocal) — **online**, 35.18% used (720.5 / 2048 GB) |
| Malware status | Clean |

So measured against the in-progress attempt's start (18:36:03 +01:00), that point was about **16 h 30 min** old; the failed snapshot attempt came roughly 3 h 54 min after it. It sits atop the full backup of 2026-12-22 02:08:24 +01:00, with a further increment from 2026-12-23 02:07:12 +01:00.

Separately, a **copy** job succeeded: Offsite Database Copy, 2026-12-25 02:12:26 → 02:20:17 +01:00, 20 GiB transferred, producing point `...0004` (Full, created 02:19:12.164 +01:00). This is a copy, not a primary backup.

## Recovery options Veeam advertises

For all four listed restore points, Veeam advertises the same four operations:

- `StartEntireVmRestore` — restore the whole VM
- `StartFCDInstantRecovery` — instant recovery (FCD)
- `StartViVMInstantRecovery` — instant recovery to vSphere
- `StartFlrRestore` — file-level restore

Caveat on the copy point: `...0004` on **LAB-OFFSITE** advertises those operations, but that repository is **offline** and 98.44% full (504 / 512 GB, 8 GB free), so its advertised operations are not backed by an available repository right now. Of the four points, only the three on LAB-PRIMARY (`...0001`, `...0002`, `...0003`) currently rest on an online repository. Advertised operations indicate what Veeam offers, not that a restore will succeed.

## Policy context

Both jobs are enabled: Production VM Backup runs daily at 02:00 local with 14-day retention to LAB-PRIMARY; Offsite Database Copy is continuous/immediate with 7-restore-point retention to LAB-OFFSITE. No unknown job membership was reported for `vm-db`.