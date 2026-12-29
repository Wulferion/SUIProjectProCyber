I'll pull the backup policy for each workload to compare them.
Here's the comparison, based on current job configuration for each workload:

## vm-db — covered by 2 jobs

| Aspect | Production VM Backup (primary) | Offsite Database Copy (copy) |
|---|---|---|
| Job type | Backup | Backup copy |
| Enabled | Yes | Yes |
| Schedule | Daily at **02:00** local time, every day of the week | Continuous (immediate — runs after the source backup, no fixed time) |
| Retention | Keep **14 days** | Keep **7 restore points** |
| Repository | **LAB-PRIMARY** | **LAB-OFFSITE** |
| GFS | Disabled (weekly, monthly, yearly all off) | Not configured |

## vm-web — covered by 1 job

| Aspect | Production VM Backup (primary) |
|---|---|
| Job type | Backup |
| Enabled | Yes |
| Schedule | Daily at **02:00** local time, every day of the week |
| Retention | Keep **14 days** |
| Repository | **LAB-PRIMARY** |
| GFS | Disabled (weekly, monthly, yearly all off) |

## Key differences

- **Primary backup is identical**: both VMs run in the same job ("Production VM Backup") with the same daily 02:00 schedule, 14-day retention, and LAB-PRIMARY destination.
- **vm-db alone has an offsite copy**: "Offsite Database Copy" continuously replicates it to LAB-OFFSITE with a 7-restore-point retention, giving vm-db a second copy that vm-web does not have.
- **Neither VM has GFS enabled**, so no weekly/monthly/yearly points are kept for either.

Note: this reflects current job configuration (which jobs each VM belongs to and how they're set up), not actual run history or restore points — let me know if you'd like to check recent backup attempts or available restore points as well.