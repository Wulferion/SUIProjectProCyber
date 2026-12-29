## Repositories over 80% utilized or offline

Only one repository matches, and it matches both criteria:

| Repository | Type | Capacity | Used | Free | Utilization | Online |
|---|---|---|---|---|---|---|
| **LAB-OFFSITE** | S3Compatible | 512 GB | 504 GB | **8 GB** | **98.44%** | **Offline** |
| LAB-PRIMARY | WinLocal | 2,048 GB | 720.5 GB | 1,327.5 GB | 35.18% | Online |

**LAB-OFFSITE** is the concern: it is both offline and nearly full, leaving only **8 GB free** of 512 GB.

## Affected jobs and workloads

One job is configured to write to LAB-OFFSITE:

**Offsite Database Copy** (BackupCopy job, ID `...000002`)
- Current state: **Stopped**, last result Success, last run 2026-12-25 02:12 (+01:00).
- It copies from the **Production VM Backup** job (primary backup of vm-db, vm-web, vm-batch), excluding **vm-web** (20 GB) and **vm-batch** (40 GB) from the copy.
- Because the target repository is offline and nearly full, this copy job cannot run meaningfully until LAB-OFFSITE is back online and has capacity. Any offsite copies it is meant to produce will be stale (most recent successful copy: 2026-12-25).

The **primary** backups are not directly blocked by LAB-OFFSITE — the **Production VM Backup** job writes to **LAB-PRIMARY** (35.18% used, ~1.3 TB free, online). Note, however, that this job's last result was **Failed** and it is currently Running at 15% progress (last run 2026-12-25 18:35 +01:00, next run 2026-12-26 02:00 +01:00). Veeam's reported message doesn't establish whether that failure relates to the repository, so I can't attribute a cause here.

## Bottom line

- **Over 80% / offline:** LAB-OFFSITE — 98.44% utilized, offline, **8 GB free**.
- **Directly affected:** the Offsite Database Copy job and its offsite restore points for the Production VM Backup workloads (vm-db, and any included objects other than the excluded vm-web/vm-batch).
- **Not affected on capacity:** the primary backups on LAB-PRIMARY (1,327.5 GB free).

If you'd like, I can pull the restore points for the production VMs to check how recent the offsite copies actually are, or look at the Production VM Backup failure history.