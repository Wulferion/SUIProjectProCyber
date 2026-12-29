I’ll check whether `vm-batch` is included in a currently configured job, then review its backup history and restore points for recovery evidence.
**Yes—`vm-batch` is currently included in a backup job, but there is no recorded recovery evidence on the connected Veeam server.**

### Policy coverage

| Setting | Current configuration |
|---|---|
| Job | **Production VM Backup** |
| Type | Primary backup |
| State | Enabled; automatic scheduling enabled |
| Schedule | Daily at **02:00**, job-local time |
| Destination repository | **LAB-PRIMARY** |
| Retention | **14 days** |
| GFS long-term retention | Disabled |

There were no unresolved job memberships, so its inclusion in this job is confirmed by current configuration.

### Recovery evidence

- **Recorded restore points:** None returned for `vm-batch`.
- **Recorded backup or copy attempts:** None returned for `vm-batch`.

Therefore, the configuration shows that `vm-batch` **should be protected going forward**, but the available records provide **no evidence of a successful backup or an existing restore point from which it could be recovered**. The empty results apply to the connected Veeam server; they do not rule out records elsewhere. Even when restore points exist, their presence and an online repository would not by themselves prove that a restore will succeed.