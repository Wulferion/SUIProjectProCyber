I'll look up `vm-db` restore points.


## Summary

**4 restore points** are recorded for `vm-db` — 3 from the primary backup job and 1 from a backup copy job.

### All recorded restore points (newest first)

| Created | Type | Job | Job type | Repository | Repo online |
|---|---|---|---|---|---|
| 2026-12-25 02:19:12.164321 +01:00 | Full | Offsite Database Copy | BackupCopy | LAB-OFFSITE | ❌ offline |
| 2026-12-25 02:06:18.865441 +01:00 | Increment | Production VM Backup | Backup | LAB-PRIMARY | ✅ online |
| 2026-12-23 02:07:12.412650 +01:00 | Increment | Production VM Backup | Backup | LAB-PRIMARY | ✅ online |
| 2026-12-22 02:08:24.502170 +01:00 | Full | Production VM Backup | Backup | LAB-PRIMARY | ✅ online |

### Direct answers

- **Oldest:** 2026-12-22 02:08:24.502170 +01:00 — Full, `Production VM Backup`, on `LAB-PRIMARY`.
- **Newest overall:** 2026-12-25 02:19:12.164321 +01:00 — Full, `Offsite Database Copy`, on `LAB-OFFSITE`.
- **Newest on an online repository:** 2026-12-25 02:06:18.865441 +01:00 — Increment, `Production VM Backup`, on `LAB-PRIMARY`. This is the newest point that is actually recoverable right now, since the newer 02:19 point sits on `LAB-OFFSITE`, which the server reports as offline.

### Caveats

- The offsite point is a **copy**, not a primary backup: it belongs to a `BackupCopy` job and a separate backup object, so `vm-db` has 3 points in the primary chain and 1 in the copy chain.
- `LAB-OFFSITE` is reported offline and 98.44% full (504 of 512 GB used, 8 GB free), so the 02:19 copy point is listed but not currently accessible.
- All four points report `malware_status: Clean` and advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFlrRestore` and `StartFCDInstantRecovery` — but those are advertised operations only and do not confirm a restore would succeed.
- This count was taken at the current server state; it includes offline points.