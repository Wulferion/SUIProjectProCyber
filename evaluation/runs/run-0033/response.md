I'll look up the restore points for `vm-db`.


## `vm-db` restore points — 4 recorded

| # | Creation time | Type | Job (type) | Repository | Repository online |
|---|---|---|---|---|---|
| 1 (newest) | 2026-12-25 02:19:12.164321 +01:00 | Full | Offsite Database Copy (BackupCopy) | LAB-OFFSITE | **No** |
| 2 | 2026-12-25 02:06:18.865441 +01:00 | Increment | Production VM Backup (Backup) | LAB-PRIMARY | Yes |
| 3 | 2026-12-23 02:07:12.412650 +01:00 | Increment | Production VM Backup (Backup) | LAB-PRIMARY | Yes |
| 4 (oldest) | 2026-12-22 02:08:24.502170 +01:00 | Full | Production VM Backup (Backup) | LAB-PRIMARY | Yes |

**Answers**

- **Count:** 4 restore points recorded for `vm-db`.
- **Oldest:** 2026-12-22 02:08:24.502170 +01:00 — a Full point from the *Production VM Backup* job on `LAB-PRIMARY` (backup "Production VM Backup", ID `20000000-0000-4000-8000-000000000001`).
- **Newest overall:** 2026-12-25 02:19:12.164321 +01:00 — a Full point from the *Offsite Database Copy* job (job type BackupCopy) on `LAB-OFFSITE`.
- **Newest on an online repository:** 2026-12-25 02:06:18.865441 +01:00 — an Increment point from *Production VM Backup* on `LAB-PRIMARY`.

**Things worth noting**

- The newest point is a **copy**, not a primary backup, and its repository `LAB-OFFSITE` is reported **offline** (S3-compatible, 98.44% utilized, 8 GB free). So the most recent copy is not currently reachable.
- Three of the four points are primary backups on `LAB-PRIMARY` (online, 35.18% utilized). That gives a primary chain of one Full plus two Increments, spanning 2026-12-22 to 2026-12-25 (all timestamps +01:00).
- All four points report malware status "Clean" and advertise `StartEntireVmRestore`, `StartFCDInstantRecovery`, `StartViVMInstantRecovery`, and `StartFlrRestore`. These are advertised operations only — together with the offline state of `LAB-OFFSITE`, they do not confirm that a restore would succeed.