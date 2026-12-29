Both workloads resolved on the connected server. Here's the comparison — note that **vm-db is covered by two jobs (a primary backup plus an offsite copy), while vm-web is covered by only one**.

## Primary backup job (shared): "Production VM Backup"

Identical configuration for both VMs:

| Setting | vm-db | vm-web |
|---|---|---|
| Job type / state | Backup, enabled | Backup, enabled |
| Schedule | Daily at 02:00, every day of the week | Daily at 02:00, every day of the week |
| Retention | 14 days | 14 days |
| GFS | Disabled (weekly/monthly/yearly all off) | Disabled (weekly/monthly/yearly all off) |
| Destination | LAB-PRIMARY (repository `40000000-0000-4000-8000-000000000001`) | LAB-PRIMARY (same repository) |

## Copy job: "Offsite Database Copy" — vm-db only

| Setting | vm-db | vm-web |
|---|---|---|
| Job type / state | Backup copy, enabled | *No copy job* |
| Schedule | Continuous (immediate mode — runs whenever new backup data appears) | — |
| Retention | 7 restore points | — |
| GFS | Disabled | — |
| Destination | LAB-OFFSITE (repository `40000000-0000-4000-8000-000000000002`) | — |

## Key takeaways

- **Identical primary protection**: both VMs share the same daily 02:00 schedule, 14-day retention, and LAB-PRIMARY destination, with no GFS tiers.
- **vm-db has an extra offsite layer**: a continuous copy to LAB-OFFSITE retaining 7 restore points, giving it a second, geographically separate recovery option that vm-web lacks.
- **Retention difference to be aware of**: vm-db's effective recovery window is up to 14 days on LAB-PRIMARY plus up to 7 restore points offsite; vm-web relies solely on the 14-day primary.
- Neither workload appeared in any unresolved job selections, so no membership ambiguity here.

This is a configuration-level comparison only — it doesn't confirm that recent runs succeeded or that restore points exist. If you'd like, I can check the backup history or restore points for either VM.