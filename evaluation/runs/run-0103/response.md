**Yes — `vm-db` is configured for redundancy**: a primary backup to **LAB-PRIMARY** and a secondary copy to **LAB-OFFSITE**. Both jobs are enabled, and there is at least one restore point in each repository. However, there are caveats below about the offsite copy's usability.

## Primary backup — "Production VM Backup"

| Item | Detail |
|---|---|
| Repository | **LAB-PRIMARY** (WinLocal, 2 TB, 1,327.5 GB free, 35.2% used, **online**) |
| Schedule | Daily at 02:00, every day |
| Retention | **14 days** (GFS disabled) |
| Latest successful backup | 2026-12-25 02:01–02:07 (+01:00), Increment, 2 GB, malware scan Clean |

## Secondary copy — "Offsite Database Copy"

| Item | Detail |
|---|---|
| Repository | **LAB-OFFSITE** (S3Compatible, 512 GB, only 8 GB free, 98.4% used, **offline**) |
| Source | Copies from the "Production VM Backup" job (excludes vm-web and vm-batch, so vm-db is included) |
| Trigger | Immediate / continuous (not a fixed schedule) — currently stopped after its last run |
| Retention | **7 restore points** (GFS disabled) |
| Latest successful copy | 2026-12-25 02:12–02:20 (+01:00), Full, ~20 GB |

## Caveats on the redundancy

1. **The offsite repository is offline and nearly full** (8 GB free of 512 GB, 98.4% used). Its restore point for vm-db (2026-12-25 02:19) advertises restore operations, but with the repository offline, that copy is not currently recoverable — and the remaining free space makes the next copy run likely to fail.
2. **The primary job's most recent run failed**: the 2026-12-25 06:01 attempt ended Failed with "Could not create VM snapshot" (no restore point created). A new attempt is currently running (started 18:36 +01:00, ~15% progress). The last *successful* primary point is from 02:06 on 12-25.
3. Neither job has GFS (grandfather-fallback-retention) enabled, so there are no long-term weekly/monthly/yearly points on either side.

**Bottom line:** redundancy exists on paper and one successful copy exists on 2026-12-25, but the offsite copy's effectiveness is compromised by the offline, ~98% full repository. I'd recommend checking LAB-OFFSITE connectivity and capacity before relying on it. Want me to look at the backup history in more detail or check whether this affects other VMs in the same jobs?