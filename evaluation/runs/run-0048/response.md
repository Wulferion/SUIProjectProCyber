I'll look up the backup policies and repository configurations for both workloads.


The key difference is that `vm-db` has a second job. Let me check the repository details for both destinations.


## Answer

Both workloads are protected by the same primary job, so their **primary schedule and retention are identical**. They differ only in that `vm-db` is additionally covered by a continuous offsite copy job.

### Job membership

| Workload | Job | Type | Enabled |
|---|---|---|---|
| `vm-db` | Production VM Backup | Backup | yes |
| `vm-db` | Offsite Database Copy | BackupCopy | yes |
| `vm-web` | Production VM Backup | Backup | yes |

`vm-web` has no copy job. Neither workload has any unresolved job selections (`unknown_membership_jobs` is empty for both).

### Schedule

| | Production VM Backup (both VMs) | Offsite Database Copy (`vm-db` only) |
|---|---|---|
| Mode | Runs automatically | Immediate |
| Cadence | Daily, every day of the week (Mon–Sun) | Continuous |
| Local time | 02:00 | n/a (no fixed time) |

### Retention

| | Production VM Backup (both VMs) | Offsite Database Copy (`vm-db` only) |
|---|---|---|
| Policy type | Days | RestorePoints |
| Quantity | 14 days | 7 restore points |
| GFS policy | Disabled (weekly/monthly/yearly all off) | Disabled; `readEntireRestorePoint` false |

Note the two jobs count retention in different units — `vm-db`'s primary job is day-based while its copy job is point-count-based, so the copy chain length is not directly comparable to the 14-day window.

### Repository destinations

| Job | Repository | Type | Online | Capacity / Used / Free | Utilization |
|---|---|---|---|---|---|
| Production VM Backup (both) | LAB-PRIMARY | WinLocal | yes | 2048 GB / 720.5 GB / 1327.5 GB | 35.18% |
| Offsite Database Copy (`vm-db`) | LAB-OFFSITE | S3Compatible | **no** | 512 GB / 504 GB / 8 GB | **98.44%** |

### Things worth flagging

- **`LAB-OFFSITE` is reported offline and 98.44% full** (8 GB free). It is the only destination for `vm-db`'s copy job, and it is the only offsite/off-platform copy path of the two workloads — `vm-web`'s sole destination is the local `LAB-PRIMARY` repository. Repository online/offline state and capacity are separate from whether any given restore point is usable; I have not verified recoverability here.
- `LAB-PRIMARY` is the single destination for both VMs' primary backups, so the two workloads share a failure domain for their primary copies.

Scope of this answer: current job configuration only. I did not check backup attempt history, restore points, or runtime job state for either workload — say the word if you want those compared too.