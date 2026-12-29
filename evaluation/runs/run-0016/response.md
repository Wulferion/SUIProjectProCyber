I'll look up the backup policy configuration for `vm-db`.


## `vm-db` — schedules and retention

Workload resolved: **vm-db** (VMware, `vcenter.lab.example\LabDC\Production\vm-db`, inventory id `vm-1201`). It is covered by two jobs. Membership is based on current job configuration; no unresolved job selections were reported.

| | Production VM Backup | Offsite Database Copy |
|---|---|---|
| Job ID | `30000000-…-0001` | `30000000-…-0002` |
| Type | Backup (primary) | Backup copy |
| Enabled | Yes | Yes |
| Schedule | Runs automatically; daily at **02:00 local time**, every day (Mon–Sun) | Type **Immediate**, schedule mode **Continuous** |
| Retention | **14 days** (type: Days) | **7 restore points** (type: RestorePoints) |
| GFS | **Disabled** | **Disabled** |
| Repository | `LAB-PRIMARY` | `LAB-OFFSITE` |

### Long-term GFS retention
**There is no long-term GFS retention in effect for `vm-db`.** The GFS policy is disabled on both jobs:

- **Production VM Backup** — GFS disabled. The sub-settings are configured but inactive: weekly (Sunday, keep 1 week), monthly (First, keep 2 months), yearly (January, keep 1 year). None of these will produce GFS restore points while `isEnabled` is false.
- **Offsite Database Copy** — GFS disabled, and `readEntireRestorePoint` is false.

So long-term retention currently depends entirely on the ordinary retention windows: 14 days on the primary job and 7 restore points on the copy job.

Notes on interpretation:
- These are **configured** policy values from current job configuration, not observed outcomes. Nothing here confirms that either job has actually run on this schedule or that points exist.
- The primary job's 14-day retention is time-based (days); the copy job's is count-based (restore points) — they are not directly comparable units.
- The offsite job being "Immediate / Continuous" describes how copies are triggered, not a timed schedule.

If you want, I can check the actual backup attempts and restore points for `vm-db` to confirm what has been produced under these settings.