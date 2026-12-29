I'll look up the workload and its restore points.


**4 restore points** are recorded for `vm-db` — 3 in the primary backup and 1 in the copy.

| # | Created (offset +01:00) | Type | Job (job type) | Repository | Repo online |
|---|---|---|---|---|---|
| 1 (newest) | 2026-12-25 02:19:12 | Full | Offsite Database Copy (BackupCopy) | LAB-OFFSITE | **No** |
| 2 | 2026-12-25 02:06:18 | Increment | Production VM Backup (Backup) | LAB-PRIMARY | Yes |
| 3 | 2026-12-23 02:07:12 | Increment | Production VM Backup (Backup) | LAB-PRIMARY | Yes |
| 4 (oldest) | 2026-12-22 02:08:24 | Full | Production VM Backup (Backup) | LAB-PRIMARY | Yes |

**Answers to your three questions:**

- **Oldest:** 2026-12-22 02:08:24 +01:00 — a Full point in the primary backup "Production VM Backup" on LAB-PRIMARY.
- **Newest overall:** 2026-12-25 02:19:12 +01:00 — a Full point in the **copy** job "Offsite Database Copy" on LAB-OFFSITE.
- **Newest on an online repository:** 2026-12-25 02:06:18 +01:00 — an Increment in "Production VM Backup" on LAB-PRIMARY (online). This is about 13 minutes older than the copy point, which sits on an offline repository.

Supporting detail: LAB-OFFSITE (S3-compatible) reports online: false and 98.44% utilized (8 GB free of 512 GB); LAB-PRIMARY (WinLocal) reports online: true, 35.18% utilized (1327.5 GB free of 2048 GB).

Two caveats: all 4 points show malware status "Clean" and advertise restore operations (entire-VM restore, instant recovery, FLR), but per the tool's own note, advertised operations and repository status do not prove a restore will succeed. Also, this is what the connected server has recorded for the workload named `vm-db`; an empty result elsewhere wouldn't prove absence on other servers, but here the search did match.