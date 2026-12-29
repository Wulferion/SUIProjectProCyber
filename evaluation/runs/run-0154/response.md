I'll start by gathering the environment snapshot: repositories, jobs, and the workload list.


Three known VMs, two repositories (LAB-OFFSITE is offline). Now the restore points per VM.


Let me check attempt history for the two VMs with points, to distinguish in-progress/failed attempts from completed points.


## Answer

**One VM qualifies: `vm-db`** — and only by about 1 minute 42 seconds.

| VM | Newest restore point on an **online** repo | Repo / job | Age at 2026-12-26 02:08 +01:00 | Older than 24 h? |
|---|---|---|---|---|
| vm-db | 2026-12-25 02:06:18 +01:00 (Increment) | LAB-PRIMARY / "Production VM Backup" (primary) | 24 h 01 m 42 s | **Yes** |
| vm-web | 2026-12-25 02:09:40 +01:00 (Full) | LAB-PRIMARY / "Production VM Backup" (primary) | 23 h 58 m 20 s | No |
| vm-batch | — none — | — | — | — |

**VMs without any restore point (listed separately):** `vm-batch`. Its restore-point query returned an empty result and its backup history is also empty, although the policy query shows it is a member of the enabled "Production VM Backup" job (daily 02:00, 14-day retention, LAB-PRIMARY). So it is configured for protection but has no recorded point on this server.

## How this was counted
- **Reference time:** 2026-12-26 02:08:00 +01:00, so the cutoff for "older than 24 hours" is points created before **2026-12-25 02:08:00 +01:00**.
- **What was counted:** the single newest restore point per VM that sits on a repository the snapshot reports as `online: true`. All three VMs from the workload search were evaluated.
- **Repository states (from the snapshot):** `LAB-PRIMARY` online (35.18% used); `LAB-OFFSITE` **offline** (S3-compatible, 98.44% used, 8 GB free). Restore-point records carry the same online flags.

## Points that were excluded, and why
- **vm-db, 2026-12-25 02:19:12 +01:00 (Full)** is its newest point overall, but it is a **copy** produced by "Offsite Database Copy" on `LAB-OFFSITE`, which is offline. It is therefore not on an online repository; `vm-db`'s qualifying point is the older primary increment above. The rest of `vm-db`'s primary points (2026-12-23 02:07:12, 2026-12-22 02:08:24, both on LAB-PRIMARY) are older still.
- **vm-db in-progress attempt, started 2026-12-25 18:36:03 +01:00** — task state "Working", no result, `restore_point_id: null`, 0 bytes transferred. It has not created a point and does not count. The parent job "Production VM Backup" shows status Running (15%), last_result Failed, last_run 2026-12-25 18:35:10 +01:00, next run 2026-12-26 02:00 +01:00.
- **vm-db failed attempt, 2026-12-25 06:01:04–06:04:06 +01:00** — Stopped/Failed with message "Could not create VM snapshot", no restore point. That is Veeam's reported message only; the underlying cause is not established here.

## Caveats
- `vm-web` is borderline: its only point was 1 m 40 s short of the 24-hour mark at the reference time, so it would qualify a couple of minutes later with no new backup.
- An online repository and the advertised `allowed_operations` (StartEntireVmRestore, FLR, instant recovery) on these points do **not** demonstrate that a restore would succeed.
- Every listed point reports `malware_status: Clean`.
- These results describe backup objects known to the connected server; an empty search is not proof that a backup does not exist elsewhere.