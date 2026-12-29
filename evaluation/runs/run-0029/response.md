I'll look up the backup policy and current status for `vm-db`.
**Short answer: `vm-db` has no long-term GFS retention configured — GFS is disabled on both of its jobs.** It's covered by two jobs: a daily primary backup with 14-day retention, and a continuous offsite copy with 7-restore-point retention.

Resolved workload: `vm-db` (VMware, `vm-1201`, `vcenter.lab.example\LabsDC\Production\vm-db`) — ID `10000000-0000-4000-8000-000000000001`.

## Backup schedule & retention

| | Primary backup | Offsite copy |
|---|---|---|
| **Job** | Production VM Backup | Offsite Database Copy |
| **Job ID** | `30000000-0000-4000-8000-000000000001` | `30000000-0000-4000-8000-000000000002` |
| **Type** | Backup | BackupCopy |
| **Enabled** | Yes | Yes |
| **Schedule** | Automatic, daily at **02:00** local time, every day (Mon–Sun) | Immediate / continuous (no fixed time) |
| **Retention** | **14 days** | **7 restore points** |
| **Destination** | LAB-PRIMARY (`40000000-…-000000000001`) | LAB-OFFSITE (`40000000-…-000000000002`) |

## GFS (long-term retention)

GFS is **disabled on both jobs**. The configured-but-inactive values on the primary backup are:

| GFS tier | Enabled | Configured setting (inactive) |
|---|---|---|
| Weekly | No | Sunday, keep 1 week |
| Monthly | No | First of month, keep 2 months |
| Yearly | No | January, keep 1 year |

The offsite copy job has a GFS block present in configuration as well, but it is disabled and only shows a `readEntireRestorePoint: false` flag — no weekly/monthly/yearly tiers are defined for it.

## Things worth noting

- **Effective retention window is 14 days** on the primary repository and the last 7 restore points offsite. Anything you'd want to recover from more than two weeks ago currently has no long-term GFS point to fall back on.
- These are **configuration** values read from current job settings, not proof that restore points were actually created or retained as expected. If you want, I can pull the recent backup attempt history and recorded restore points for `vm-db` to confirm the 14-day window is actually being met — particularly for the 02:00 daily schedule.
- The policy report showed no unresolved job selections for this VM, so there's no ambiguity about which jobs include `vm-db`.