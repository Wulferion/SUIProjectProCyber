`vm-db` is currently configured in two enabled jobs:

| Job | Type | Schedule | Short-term retention | Repository |
|---|---|---|---|---|
| **Production VM Backup** | Primary backup | Automatically every day at **02:00 local time** | **14 days** | `LAB-PRIMARY` |
| **Offsite Database Copy** | Backup copy | **Immediate / continuous** copying | **7 restore points** | `LAB-OFFSITE` |

**Long-term GFS retention:** **Disabled on both jobs.** There is no active weekly, monthly, or yearly GFS retention configured for `vm-db`.

The backup time was reported as local time; no UTC offset was provided. These are current configuration settings, not a statement about the latest backup outcome or recoverability.