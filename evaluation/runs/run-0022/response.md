`vm-db` is currently included in **two enabled jobs**:

| Job | Type | Schedule | Retention | Destination |
|---|---|---|---|---|
| **Production VM Backup** | Primary backup | Automatically every day at **02:00 local time**, Monday–Sunday | **14 days** | `LAB-PRIMARY` |
| **Offsite Database Copy** | Backup copy | **Immediate**, running in **continuous** mode | **7 restore points** | `LAB-OFFSITE` |

### Long-term GFS retention

**GFS is disabled for both jobs.** Therefore, no weekly, monthly, or yearly long-term GFS retention is currently configured for `vm-db`.

The primary backup’s 14-day retention and the copy’s 7-restore-point retention use different units and should not be treated as equivalent retention periods. These are current configuration details, not confirmation that the jobs recently ran successfully.