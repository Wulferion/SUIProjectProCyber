I’ll check both workloads’ current backup policies, including confirmed jobs, schedules, retention, and destinations.
**The primary backup configuration is identical for both VMs. The main difference is that `vm-db` also has an offsite backup copy; `vm-web` has no confirmed copy job.**

| Workload | Job and type | Schedule | Retention | GFS | Repository destination |
|---|---|---|---|---|---|
| `vm-db` | **Production VM Backup** — Backup | Automatic, daily at **02:00 local time**, every day | **14 days** | Disabled | **LAB-PRIMARY** |
| `vm-web` | **Production VM Backup** — Backup | Automatic, daily at **02:00 local time**, every day | **14 days** | Disabled | **LAB-PRIMARY** |
| `vm-db` | **Offsite Database Copy** — Backup Copy | **Immediate**, continuous schedule mode | **7 restore points** | Disabled | **LAB-OFFSITE** |

All listed jobs are enabled in the current configuration. The copy job’s **7-restore-point** retention is a different measure from the primary job’s **14-day** retention.

No unresolved job memberships were reported for either workload, so there is no confirmed offsite copy destination for `vm-web`. These are configuration details, not an indication of current job runtime state or repository availability.