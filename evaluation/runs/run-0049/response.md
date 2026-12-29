I'll look up the backup policies for both workloads.


Both workloads confirmed. Let me check the destination repositories for context.


## Summary

`vm-db` and `vm-web` share the **same primary backup job and identical primary schedule/retention**. The only difference in coverage is that `vm-db` is **also** a member of an offsite copy job, while `vm-web` is not.

## Per-workload configuration (as currently configured)

| | **vm-db** | **vm-web** |
|---|---|---|
| Primary job | Production VM Backup (`30000000-…-0001`) | Production VM Backup (`30000000-…-0001`) — same job |
| Type | Backup | Backup |
| Job enabled | Yes | Yes |
| Schedule | Automatic, daily at 02:00 local, every day (Mon–Sun) | Automatic, daily at 02:00 local, every day (Mon–Sun) |
| Retention | 14 days | 14 days |
| GFS | Disabled (weekly/monthly/yearly all off) | Disabled (weekly/monthly/yearly all off) |
| Primary repository | LAB-PRIMARY (`40000000-…-0001`) | LAB-PRIMARY (`40000000-…-0001`) |
| Copy job | Offsite Database Copy (`30000000-…-0002`) — **BackupCopy**, enabled | *None — no copy job* |
| Copy schedule | Immediate / continuous (continuous mode, not time-based) | — |
| Copy retention | 7 restore points | — |
| Copy repository | LAB-OFFSITE (`40000000-…-0002`) | — |
| Unresolved job selections | None reported | None reported |

## Key differences

1. **Copy coverage:** `vm-db` has a second protection tier — a continuous backup copy to LAB-OFFSITE retaining 7 restore points. `vm-web` has only its primary backup; there is no secondary/offsite copy configured for it.
2. **Retention semantics differ:** the primary job uses *day-based* retention (14 days), while the `vm-db` copy job uses *restore-point-count* retention (7 points). These are not directly comparable units.
3. **Everything else is identical** — both are in the one shared "Production VM Backup" job, so they share the same 02:00 daily schedule, the same 14-day retention, and the same LAB-PRIMARY destination. Membership is based on current configuration only, not backup history.

## Repository state (context, not a restore guarantee)

| Repository | Type | Online | Used / Capacity | Utilization |
|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | Yes | 720.5 / 2048.0 GB | 35.18% (1327.5 GB free) |
| LAB-OFFSITE | S3Compatible | **No** | 504.0 / 512.0 GB | **98.44%** (8.0 GB free) |

Two caveats worth flagging for `vm-db`'s copy tier: LAB-OFFSITE is reported **offline** and effectively full (8 GB free). An online/offline flag and advertised schedule do not establish that copies are actually landing or that a restore from that destination would succeed — I have not checked copy attempt outcomes or restore points here. Let me know if you'd like the backup history and restore points for either workload reviewed.