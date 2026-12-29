I'll look up `vm-db` first.


## Restore points for `vm-db`

**4 restore points are recorded** for `vm-db` (VMware, `vcenter.lab.example\LabDC\Production\vm-db`): 3 primary backups and 1 copy.

| # | Created | Type | Job (job type) | Repository | Repo online |
|---|---|---|---|---|---|
| 1 (newest) | 2026-12-25 02:19:12.164321 +01:00 | Full | Offsite Database Copy (BackupCopy) | LAB-OFFSITE | **No** |
| 2 (newest on an online repo) | 2026-12-25 02:06:18.865441 +01:00 | Increment | Production VM Backup (Backup) | LAB-PRIMARY | Yes |
| 3 | 2026-12-23 02:07:12.412650 +01:00 | Increment | Production VM Backup (Backup) | LAB-PRIMARY | Yes |
| 4 (oldest) | 2026-12-22 02:08:24.502170 +01:00 | Full | Production VM Backup (Backup) | LAB-PRIMARY | Yes |

**Direct answers**

- **Oldest:** 2026-12-22 02:08:24.502170 +01:00 — a Full, from the primary job *Production VM Backup*, on LAB-PRIMARY.
- **Newest:** 2026-12-25 02:19:12.164321 +01:00 — a Full, from the copy job *Offsite Database Copy*, on LAB-OFFSITE.
- **Newest on an online repository:** 2026-12-25 02:06:18.865441 +01:00 — an Increment from *Production VM Backup* on LAB-PRIMARY.

**Points to be careful about**

- The newest overall point is a **backup copy, not a primary**, and its repository LAB-OFFSITE is reported **offline** by the repository inventory. The newest point you could act on with a currently online repository is the 02:06:18 increment on LAB-PRIMARY.
- LAB-OFFSITE is also nearly full (504.0 GB used of 512.0 GB, 98.44%), while LAB-PRIMARY is 35.18% used and online.
- All 4 points report `malware_status: Clean` and advertise the same operations (entire-VM restore, instant recovery, FLR). Advertised operations and repository online state are not proof that a restore will succeed. I did not verify a restore, and I did not check backup history for failed or in-progress attempts.