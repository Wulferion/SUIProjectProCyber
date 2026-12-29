I'll look up `vm-db` and pull its backup details.


Now the restore points and policy details.


## Latest completed attempt: failed

**Job:** Production VM Backup (primary, ID `30000000-…-0001`, enabled, daily 02:00)

| Field | Value |
|---|---|
| Attempt ID | `80000000-…-0006` (session `70000000-…-0005`) |
| Start | 2026-12-25 06:01:04 +01:00 |
| End | 2026-12-25 06:04:06 +01:00 |
| State / result | Stopped / **Failed** |
| Veeam message | "Could not create VM snapshot" |
| Restore point created | none (`restore_point_id` null) |
| Transferred | 0 bytes |

Veeam's recorded message is "Could not create VM snapshot". That is the reported task failure only — the tool output does not establish why the snapshot failed.

Also worth knowing: a **newer attempt is still in progress** — started 2026-12-25 18:36:03 +01:00, state *Working*, no result yet (job shows Running, 15%). So the 06:01 failure is the latest *completed* attempt, not the latest attempt.

## Last successful primary backup

| Field | Value |
|---|---|
| Attempt ID | `80000000-…-0003` (session `70000000-…-0003`) |
| Start → End | 2026-12-25 02:01:04 +01:00 → 02:07:09 +01:00 |
| Result | Success, 2,147,483,648 bytes (~2 GiB) transferred |
| Restore point | `50000000-…-0003`, created 2026-12-25 02:06:18 +01:00, type **Increment**, malware status Clean |
| Repository | LAB-PRIMARY (WinLocal, online, 35.18% used) |

So the most recent good primary point is the 2026-12-25 02:06 +01:00 incremental; the 06:01 failure left it as the newest primary point.

Separately, a **copy** (Offsite Database Copy, S3Compatible target LAB-OFFSITE) succeeded at 02:12:26 → 02:20:17 +01:00 the same day, producing point `50000000-…-0004` (Full, created 02:19:12 +01:00, Clean). Note that LAB-OFFSITE reports **offline**, 98.44% full (8 GB free of 512 GB).

## Recovery options Veeam lists

For the latest primary point (`50000000-…-0003`) on LAB-PRIMARY, `allowed_operations` are:

- StartEntireVmRestore
- StartFCDInstantRecovery
- StartViVMInstantRecovery
- StartFlrRestore

All three points currently visible list the same four operations (the older primary points are 2026-12-23 02:07:12 +01:00 and 2026-12-22 02:08:24 +01:00 establishments, both Clean, both on LAB-PRIMARY).

Caveat: these are *advertised* operations, not proof a restore will succeed. The same four are advertised for the offsite copy point `50000000-…-0004`, but its repository LAB-OFFSITE is offline, so that point is not actually usable right now. Retention on the primary job is 14 days (Days-based, GFS disabled), so the primary point is within policy.