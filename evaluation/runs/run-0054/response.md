**Both VMs share the same primary backup schedule, retention, and repository. The difference is that `vm-db` also has an enabled offsite backup copy; `vm-web` does not.**

| Workload | Job and type | Schedule | Retention | Repository destination |
|---|---|---|---|---|
| `vm-db` | **Production VM Backup** — Backup | Enabled; automatic daily at **02:00 local time**, every day | **14 days**; GFS disabled | **LAB-PRIMARY** (`40000000-0000-4000-8000-000000000001`) |
| `vm-web` | **Production VM Backup** — Backup | Enabled; automatic daily at **02:00 local time**, every day | **14 days**; GFS disabled | **LAB-PRIMARY** (`40000000-0000-4000-8000-000000000001`) |
| `vm-db` only | **Offsite Database Copy** — Backup Copy | Enabled; **immediate**, continuous mode | **7 restore points**; GFS disabled | **LAB-OFFSITE** (`40000000-0000-4000-8000-000000000002`) |

The copy job’s **7-restore-point** retention is not directly equivalent to the primary job’s **14-day** retention. No unresolved job-membership selections were reported for either workload. The schedule’s local-time value did not include a timezone offset.