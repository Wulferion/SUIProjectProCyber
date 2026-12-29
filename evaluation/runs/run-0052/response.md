Both VMs share the **same primary backup job and retention**, but only **`vm-db` has an additional offsite backup copy**.

| Workload | Job | Type | Schedule | Retention | Repository destination |
|---|---|---|---|---|---|
| `vm-db` | **Production VM Backup** | Primary backup | Automatically every day at **02:00 local time** | **14 days** | **LAB-PRIMARY** |
| `vm-web` | **Production VM Backup** | Primary backup | Automatically every day at **02:00 local time** | **14 days** | **LAB-PRIMARY** |
| `vm-db` | **Offsite Database Copy** | Backup copy | **Immediate**, continuous mode | **7 restore points** | **LAB-OFFSITE** |

**Key differences:**
- `vm-db` has both a primary backup and an offsite copy; `vm-web` has only the confirmed primary backup job.
- The primary retention is time-based (**14 days**), while the offsite copy uses point-based retention (**7 restore points**), so they are not directly equivalent.
- All three jobs are enabled, and **GFS retention is disabled** for both the shared primary job and the database copy job.
- No unresolved job memberships were reported for either workload.