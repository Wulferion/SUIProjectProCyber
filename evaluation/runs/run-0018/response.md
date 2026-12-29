I'll look up `vm-db` and pull its configured job policy.


## `vm-db` — schedules & retention

Resolved to **vm-db** (VMware, `vcenter.lab.example\LabDC\Production\vm-db`). Two jobs include it: one primary backup and one backup copy. No unresolved job selections were reported.

| | **Production VM Backup** | **Offsite Database Copy** |
|---|---|---|
| Job ID | `30000000-…-000000000001` | `30000000-…-000000000002` |
| Type | Backup (**primary**) | BackupCopy (**secondary copy**) |
| Enabled | Yes | Yes |
| Schedule | Runs automatically; daily at **02:00** local time, every day (Mon–Sun) | **Immediate / Continuous** (runs continuously, not on a timed schedule) |
| Retention | **14 days** (restore-point age) | **7 restore points** (count-based) |
| Repository | `LAB-PRIMARY` | `LAB-OFFSITE` |
| GFS | **Disabled** | **Disabled** |

### Long-term (GFS) retention
**No GFS retention is configured on either job.** This means there is no weekly, monthly, or yearly long-term archival of `vm-db` — retention stops at 14 days on `LAB-PRIMARY` and 7 restore points on `LAB-OFFSITE`.

For completeness, the dormant GFS values carried in the job config (not active, since `isEnabled: false`) are:
- **Production VM Backup:** weekly → Sunday, keep 1 week; monthly → first, keep 2 months; yearly → January, keep 1 year. Also `readEntireRestorePoint: false` is not set on this job.
- **Offsite Database Copy:** GFS disabled with `readEntireRestorePoint: false`. Weekly/monthly/yearly sub-policies were not returned.

### Notes on what this does and doesn't tell you
- This is **current job configuration only**. It reflects what the jobs are set to do, not whether the recent runs succeeded, and it does not report actual restore points that exist.
- The 14 days and 7 restore points are different retention types: the primary is **age-based**, the copy is **count-based**, so the two will not necessarily hold the same window of history.
- Both schedules are enabled in configuration; that is separate from job-level runtime state and from per-VM task outcomes.

If you want, I can check the actual backup history and restore points for `vm-db`, or the online state and capacity of `LAB-PRIMARY` / `LAB-OFFSITE`.