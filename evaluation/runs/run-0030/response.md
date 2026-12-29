`vm-db` is covered by two active jobs, **neither of which has GFS (long-term retention) enabled**:

| Job | Type | Schedule | Retention | GFS | Repository |
|---|---|---|---|---|---|
| Production VM Backup | Primary backup | Daily at **02:00** local time, every day (automatic) | **14 days** | ❌ Disabled | LAB-PRIMARY |
| Offsite Database Copy | Backup copy | Immediate / continuous (no fixed schedule) | **7 restore points** | ❌ Disabled | LAB-OFFSITE |

**Key points on long-term retention:**
- **No GFS retention is configured anywhere for `vm-db`.** On the primary job, weekly (1 week), monthly (2 months), and yearly (1 year) GFS options all exist in the configuration but are explicitly disabled. The offsite copy job also has GFS disabled.
- Effectively, the longest you can go back for `vm-db` is roughly **14 days** via the primary backup, with up to 7 restore points offsite depending on how often the copy job runs.

If you need long-term GFS points (e.g., monthly/yearly), that would need to be enabled on one of these jobs — typically the primary backup job — since nothing currently provides it. Let me know if you'd like help checking the repository capacity for that change.