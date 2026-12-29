I'll look up `vm-db` and its configured backup policy.


## `vm-db` — schedules and retention

Workload found: **vm-db** (VMware, inventory id `vm-1201`, path `vcenter.lab.example\LabDC\Production\vm-db`, backup-object UUID `10000000-0000-4000-8000-000000000001`). Two enabled jobs currently include it.

### Short answer
- **Primary backup:** daily at **02:00 local time**, every day, with **14-day (Days-based) retention** on repository `LAB-PRIMARY`.
- **Long-term GFS retention: not enabled.** The GFS policy exists on the job but is turned off, so no weekly/monthly/yearly fulls are being generated or retained.

### Job details

| | Production VM Backup | Offsite Database Copy |
|---|---|---|
| Job id | `30000000-...-000000000001` | `30000000-...-000000000002` |
| Type | Backup (primary) | BackupCopy |
| Enabled | Yes | Yes |
| Schedule | Runs automatically; **daily, 02:00 (local time)**, `Everyday` — Mon–Sun | `Immediate`, `Continuous` (runs as soon as new restore points are available; no fixed time of day) |
| Retention | `Days` × **14** | `RestorePoints` × **7** |
| Repository | `LAB-PRIMARY` (`40000000-...-000000000001`) | `LAB-OFFSITE` (`40000000-...-000000000002`) |
| GFS | **Disabled** | **Disabled** |

### GFS (long-term) policy detail
On **Production VM Backup**, `gfs_policy.isEnabled = false`. The sub-options present in the configuration, all also individually disabled, are:

| Tier | Enabled | Setting stored | Keep for |
|---|---|---|---|
| Weekly | No | `sunday` | 1 week |
| Monthly | No | `First` | 2 months |
| Yearly | No | `January` | 1 year |

Because both the parent flag and each tier are off, these values are inert — they describe what *would* apply, not what is currently being kept. The copy job's GFS block likewise has `isEnabled = false` (with `readEntireRestorePoint = false`).

### Caveats on scope
- No unresolved job selections were reported for `vm-db` (`unknown_membership_jobs` is empty), so this reflects confirmed job membership based on current configuration.
- This is **configuration only**. It does not indicate whether the most recent runs succeeded, what restore points actually exist, or whether the repositories are online. If you want that, I can pull backup history, restore points, or repository state.
- Times are reported as job-local time as configured; the tool response gives the time of day without a UTC offset.