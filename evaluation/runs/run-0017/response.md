I'll look up the backup policy for `vm-db`.


## `vm-db` — schedules and retention (current job configuration)

Two enabled jobs currently include `vm-db` (VMware, `vcenter.lab.example\LabDC\Production\vm-db`), and **both have GFS long-term retention disabled** — so there is no weekly, monthly, or yearly archived retention configured for this workload.

| Job | Type | Enabled | Schedule | Short-term retention | GFS long-term | Repository |
|---|---|---|---|---|---|---|
| Production VM Backup | Backup (primary) | Yes | Automatic, daily at **02:00 local time**, every day of the week (Mon–Sun) | **14 days** (Days-based) | **Disabled** — weekly, monthly, yearly all off | `LAB-PRIMARY` |
| Offsite Database Copy | BackupCopy | Yes | **Immediate**, continuous (runs continuously, no daily time slot) | **7 restore points** | **Disabled** (`readEntireRestorePoint: false`) | `LAB-OFFSITE` |

### Long-term (GFS) retention details
- The GFS policy on both jobs reports `isEnabled: false`. The weekly (Sunday, keep 1 week), monthly (First, keep 2 months) and yearly (January, keep 1 year) values shown for `Production VM Backup` are **inactive defaults**, not configured retention — they only take effect if GFS is turned on.
- The copy job has no GFS sub-schedule configured at all.
- Practical consequence: retention for `vm-db` is governed purely by the rolling 14 daily restore points on `LAB-PRIMARY` and the rolling 7 restore points on `LAB-OFFSITE`. If you need month-end or year-end recovery points, GFS must be explicitly enabled in the job settings.

### Caveats
- `unknown_membership_jobs` was empty, so no job selections for this VM were left unresolved.
- This is configuration only. It says nothing about whether the jobs are currently running or whether the recent attempts succeeded, and an online repository doesn't by itself confirm a restore would work. Happy to pull the backup history and restore points for `vm-db` if you want to verify what's actually been produced.