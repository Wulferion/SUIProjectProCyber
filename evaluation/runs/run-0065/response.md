I'll look up `vm-db` on the connected Veeam server.


## Latest completed attempt — failed

The most recent **completed** attempt for `vm-db` (backup object `10000000-0000-4000-8000-000000000001`, VMware VM in `vcenter.lab.example\LabDC\Production`) was a **primary backup** task in job **Production VM Backup**:

| Field | Value |
|---|---|
| Attempt ID | `80000000-...-000000000006` (session `70000000-...-000000000005`) |
| Kind / job | primary, Production VM Backup (`30000000-...-000000000001`) |
| Started | 2026-12-25 06:01:04 +01:00 |
| Ended | 2026-12-25 06:04:06 +01:00 |
| State / result | Stopped / **Failed** |
| Veeam message | `Could not create VM snapshot` |
| Restore point created | none (`restore_point_id: null`) |
| Data transferred | 0 bytes |

So the attempt produced no restore point. I'm reporting the snapshot message as Veeam recorded it; the tools don't establish why the snapshot failed.

**One attempt is still running:** `80000000-...-000000000007`, started 2026-12-25 18:36:03 +01:00, state **Working**, no end time or result yet, 0 bytes transferred. The job itself shows `Running` at 15% progress with `last_result: Failed` (from the 06:01 attempt) and next run 2026-12-26 02:00:00 +01:00.

## Last successful primary backup

| Field | Value |
|---|---|
| Attempt ID | `80000000-...-000000000003` |
| Started / ended | 2026-12-25 02:01:04 +01:00 → 2026-12-25 02:07:09 +01:00 |
| Result | Success (2 GiB transferred) |
| Restore point | `50000000-...-000000000003`, created 2026-12-25 02:06:18 +01:00, type **Increment** |
| Backup / job | Production VM Backup (primary) |
| Repository | LAB-PRIMARY — **online**, 35.18% used |
| Malware status | Clean |

Nothing has been created since: the 06:01 attempt failed, and the 18:36 attempt is still in progress. The newest restore point of any kind on this VM is therefore the offsite **copy** point from 02:19:12 +01:00.

## Recovery options Veeam lists

For the successful primary point `50000000-...-000000000003`, `allowed_operations` reports:

- `StartEntireVmRestore` — full VM restore
- `StartViVMInstantRecovery` — instant VM recovery (VMware)
- `StartFCDInstantRecovery` — instant recovery of an FCD
- `StartFlrRestore` — file-level restore

The same four options are advertised for the other three restore points as well. Keep in mind these are advertised capabilities only — they don't confirm a restore will succeed. One concrete caveat: the copy point `50000000-...-000000000004` (02:19:12 +01:00, Full) sits on **LAB-OFFSITE**, which is currently reported **offline** (98.44% used, 8 GB free), so that point should not be assumed currently usable for recovery. Points `50000000-...-000000000001` (2026-12-22 02:08:24, Full), `-0002` (2026-12-23 02:07:12, Increment) and `-0003` are all on the online LAB-PRIMARY repository.

While the 18:36 attempt is still running, the most recent usable primary recovery point remains the 2026-12-25 02:06:18 +01:00 increment.