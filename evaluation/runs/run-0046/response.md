I'll look up the backup policies for both workloads.


## Answer

`vm-db` and `vm-web` have **identical primary backup configuration** — both are members of the same job, `Production VM Backup`, with the same schedule, retention, and repository. The only difference is that **`vm-db` is additionally covered by a second job, `Offsite Database Copy`**, which `vm-web` is not.

### Primary backups (shared)

| | vm-db | vm-web |
|---|---|---|
| Job | Production VM Backup (`30000000-…-0001`) | Production VM Backup (`30000000-…-0001`) |
| Type | Backup (primary) | Backup (primary) |
| Enabled | Yes | Yes |
| Schedule | Daily, every day, 02:00 local time, run automatically | Same |
| Retention | 14 days | 14 days |
| GFS | Disabled (weekly/monthly/yearly all off) | Disabled |
| Repository | LAB-PRIMARY | LAB-PRIMARY |

### Copy jobs

| | vm-db | vm-web |
|---|---|---|
| Copy job | Offsite Database Copy (`30000000-…-0002`) | None configured |
| Type | BackupCopy | — |
| Enabled | Yes | — |
| Schedule | Immediate / continuous | — |
| Retention | 7 restore points | — |
| Repository | LAB-OFFSITE | — |

### Notes worth flagging

- **`vm-web` has no offsite copy configured.** If the intent is that both workloads have an offsite copy, `vm-web` is the gap.
- **LAB-OFFSITE is reported offline and nearly full** (504.0 of 512.0 GB used, 98.44%, `online: false`). The `Offsite Database Copy` job is configured and enabled, but that is current configuration only — I have not verified whether copies are actually landing, and an offline repository at that utilization is a real constraint on the copy job. Repository online state does not by itself confirm restores would succeed.
- **LAB-PRIMARY is online** (720.5 of 2048.0 GB used, 35.18%).
- `unknown_membership_jobs` was empty for both workloads, so no unresolved job selections were reported.

This reflects current job configuration only. I did not check backup attempt history or restore points for either workload — let me know if you want the actual success/failure record or the available restore points compared.