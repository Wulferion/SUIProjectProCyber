I'll look up the backup policies for both workloads.


## Summary

`vm-web` and `vm-db` share the same primary backup job, schedule, and retention. The difference is that **`vm-db` is additionally covered by an offsite backup copy job, `vm-web` is not.**

| | `vm-db` | `vm-web` |
|---|---|---|
| Jobs it is a member of | `Production VM Backup` (Backup) + `Offsite Database Copy` (BackupCopy) | `Production VM Backup` (Backup) only |
| Unresolved job selections | none | none |

## Schedules

| Job | Type | Enabled | Schedule |
|---|---|---|---|
| `Production VM Backup` (both VMs) | Backup | yes | Runs automatically; daily at **02:00 local time**, every day (Mon–Sun) |
| `Offsite Database Copy` (`vm-db` only) | BackupCopy | yes | **Immediate / Continuous** — triggered by new restore points rather than a clock time |

## Retention policies

| Job | Retention | GFS |
|---|---|---|
| `Production VM Backup` | **14 days** (type: Days) | Disabled — no weekly, monthly, or yearly GFS points retained |
| `Offsite Database Copy` | **7 restore points** (type: RestorePoints) | Disabled (`readEntireRestorePoint` false) |

Note the retention is expressed in different units: the primary job keeps 14 *days* of backups, while the copy job keeps 7 *restore points* — for a VM with an everyday schedule that works out to about a week of daily points, not 14 days.

## Repository destinations

| Job | Repository | Type | Online now | Capacity / Free | Utilization |
|---|---|---|---|---|---|
| `Production VM Backup` | `LAB-PRIMARY` | WinLocal | yes | 2048.0 GB / 1327.5 GB free | 35.18% |
| `Offsite Database Copy` | `LAB-OFFSITE` | S3Compatible | **no** | 512.0 GB / 8.0 GB free | 98.44% |

## Things worth noting

- **`vm-web` has no offsite copy protection.** Its only configured destination is the local `LAB-PRIMARY` repository, so nothing in the current configuration puts `vm-web` backups offsite.
- **`LAB-OFFSITE` is currently reported offline and 98.44% full** (8.0 GB free of 512.0 GB). This is repository state, not policy, but it is the destination the `vm-db` copy job depends on.
- Both repositories are online/offline states as reported at the time of this lookup; an online repository does not by itself confirm that a restore would succeed.

This is a comparison of *current configuration* only — it does not reflect whether recent backup or copy attempts actually succeeded. Let me know if you want the recent attempt history or restore points for either VM.