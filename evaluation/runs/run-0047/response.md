I'll look up the backup policy configuration for both workloads.


## Comparison: `vm-db` vs `vm-web`

### Schedule

| | `vm-db` | `vm-web` |
|---|---|---|
| **Primary job** | Production VM Backup (Backup) | Production VM Backup (Backup) — same job |
| Enabling | Enabled | Enabled |
| Schedule | Daily, every day (Mon–Sun) at **02:00 local time**, run automatically on | Identical |
| **Copy job** | Offsite Database Copy (BackupCopy), enabled | **None configured** |
| Copy schedule | Immediate / Continuous (runs continuously, not time-based) | — |

`vm-db` and `vm-web` share the same primary backup job, so their primary schedule is identical. The key difference is that `vm-db` is additionally a member of a backup-copy job, `vm-web` is not.

### Retention

| | `vm-db` | `vm-web` |
|---|---|---|
| **Primary (LAB-PRIMARY)** | 14 days (`type: Days`) | 14 days (`type: Days`) |
| **Copy (LAB-OFFSITE)** | 7 restore points (`type: RestorePoints`) | — |

Note the two jobs use **different retention units**: days for the primary job, restore-point count for the copy job. So "7 restore points" cannot be directly compared to "14 days" — the copy retention window depends on how many points actually accumulate, not on elapsed time. GFS long-term retention is disabled on all jobs for both workloads (weekly, monthly, and yearly all off).

### Repository destinations

| Repository | Used by | Type | Capacity | Used | Free | Online |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | `vm-db`, `vm-web` (primary) | WinLocal | 2048 GB | 720.5 GB (35.2%) | 1327.5 GB | Yes |
| LAB-OFFSITE | `vm-db` only (copy) | S3Compatible | 512 GB | 504 GB (98.4%) | 8 GB | **No** |

### Points worth flagging

- **Coverage gap:** `vm-web` has no copy job, so it has no offsite copy destination at all. Any secondary/offsite protection for `vm-web` would have to come from somewhere not shown in this configuration.
- **`vm-db`'s copy destination is currently offline** and nearly full (98.4% used, 8 GB free). Both observations are from the repository list at query time. A configured copy destination is not the same as an available one, and I can't tell from these calls whether the continuous copy job is currently succeeding — that would need the backup history or job runtime state.
- Membership above is based on **current job configuration**, per the policy tool; it is not derived from backup history. Neither lookup returned any unresolved job selections (`unknown_membership_jobs` was empty for both), so there are no ambiguous memberships left out.

Would you like me to check recent backup attempts for either workload, or the runtime state of the two jobs, to see how this configuration is actually playing out?