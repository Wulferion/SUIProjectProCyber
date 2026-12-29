I'll start by finding the workload and its restore points.


## Restore points for `vm-db`

**4 restore points** are recorded for `vm-db` (VMware, `vm-1201`, `vcenter.lab.example\LabDC\Production`), spanning 2026-12-22 to 2026-12-25.

| # | Creation time | Type | Backup / job | Job type | Repository | Online? |
|---|---|---|---|---|---|---|
| 1 | 2026-12-25T02:19:12+01:00 | Full | Offsite Database Copy | BackupCopy | LAB-OFFSITE | **No** |
| 2 | 2026-12-25T02:06:18+01:00 | Increment | Production VM Backup | Backup | LAB-PRIMARY | Yes |
| 3 | 2026-12-23T02:07:12+01:00 | Increment | Production VM Backup | Backup | LAB-PRIMARY | Yes |
| 4 | 2026-12-22T02:08:24+01:00 | Full | Production VM Backup | Backup | LAB-PRIMARY | Yes |

**Oldest point:** 2026-12-22T02:08:24+01:00 — a Full, held in `Production VM Backup` on LAB-PRIMARY (point ID `50000000-…-000000000001`).

**Newest point overall:** 2026-12-25T02:19:12+01:00 — a Full in the `Offsite Database Copy` job, but it sits on **LAB-OFFSITE, which reports `repository_online: false`**, so it is not currently reachable.

**Newest point on an online repository:** 2026-12-25T02:06:18+01:00, an Increment from `Production VM Backup` on LAB-PRIMARY (point ID `50000000-…-000000000003`). This is about 13 minutes older than the newest recorded point.

Notes and caveats:
- 3 of the 4 points are primary backups (`Production VM Backup`, job type `Backup`) on LAB-PRIMARY; 1 is a **copy** (`Offsite Database Copy`, job type `BackupCopy`) on LAB-OFFSITE. The copy is the newest recorded point but is the one on the offline repository.
- All four points report `malware_status: Clean`.
- The offline point lists allowed operations (`StartEntireVmRestore`, instant recovery, FLR), but per the tool's own caveat, advertised operations and repository status do not prove a restore will succeed. The LAB-OFFSITE point in particular cannot be exercised while that repository is offline.
- Restore points here are recorded entries only; I did not verify backup-attempt outcomes or job state, so this count doesn't by itself confirm the points are independently usable. Let me know if you want the attempt history or job/repository status pulled for these jobs.