`vm-db` is currently included in **two enabled jobs**:

| Job | Type | Schedule | Retention | Destination | Long-term GFS |
|---|---|---|---|---|---|
| **Production VM Backup** | Primary backup | Automatically every day at **02:00** (job-local time; timezone offset not provided) | **14 days** | `LAB-PRIMARY` | **Disabled** |
| **Offsite Database Copy** | Backup copy | **Immediate / continuous** copying rather than a fixed daily schedule | **7 restore points** | `LAB-OFFSITE` | **Disabled** |

**Long-term retention:** No weekly, monthly, or yearly GFS retention is active for either job. Retention is therefore limited to the primary job’s 14-day policy and the copy job’s 7-restore-point policy.

This reflects current job configuration, not recent backup success or restore recoverability.