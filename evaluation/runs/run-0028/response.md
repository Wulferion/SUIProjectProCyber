`vm-db` is covered by two confirmed backup jobs. Neither has GFS (grandfather-father-son) retention enabled, so there is currently no long-term GFS retention for this VM. Details below:

## Job 1: Production VM Backup (primary backup)

| Setting | Value |
|---|---|
| Type | Backup |
| Status | Enabled |
| Schedule | Automatic, daily at **02:00 local time**, every day of the week |
| Retention | By days — keep **14 days** of restore points |
| GFS policy | **Disabled** (weekly, monthly, and yearly all off) |
| Repository | LAB-PRIMARY |

## Job 2: Offsite Database Copy (copy job)

| Setting | Value |
|---|---|
| Type | Backup copy |
| Status | Enabled |
| Schedule | Immediate / continuous (no fixed daily schedule) |
| Retention | By restore points — keep **7 restore points** |
| GFS policy | **Disabled** |
| Repository | LAB-OFFSITE |

### Key takeaways

- **Effective retention today:** 14 days on the primary repository (LAB-PRIMARY) and 7 restore points offsite (LAB-OFFSITE).
- **No long-term GFS retention exists** — the GFS settings are configured but switched off on both jobs. If you were expecting weekly/monthly/yearly points, they are not being created under the current configuration.
- No unresolved job memberships were reported for `vm-db`.

If you'd like long-term GFS retention (e.g., weekly points kept for several weeks), that would need to be enabled in one of these job settings in the Veeam console — the disabled weekly/monthly/yearly slots are there but inactive.