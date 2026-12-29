## Is `vm-batch` recoverable?

**Short answer: it is configured for backup, but there is no evidence it can currently be recovered.** No backup attempts or restore points exist for this VM on the connected server.

### Policy coverage

`vm-batch` is included in one backup job:

| Job | Type | Enabled | Schedule | Retention | Repository |
|---|---|---|---|---|---|
| Production VM Backup | Backup | Yes | Daily at 02:00 (all days) | 14 days | LAB-PRIMARY |

GFS (weekly/monthly/yearly) is disabled. No copy job is configured for this VM — the only copy job in the environment (**Offsite Database Copy**) is stopped and is not listed as a destination for `vm-batch`.

### Evidence of recoverability

All recoverability checks came back empty:

- **Restore points:** none recorded.
- **Backup history:** no attempts at all for this VM (the search succeeded but returned nothing).
- **Backup status:** `latest_attempt`, `latest_completed_attempt`, `latest_successful_primary_backup`, and `latest_successful_copy` are all `null`.

So while a policy covers the VM, **no backup has ever been attempted or completed for it**, which means there is no restore point to recover from.

### Additional context

The job that covers `vm-batch` (**Production VM Backup**) is currently **Running** at 15% progress, with a `last_result` of **Failed** (last run 2026-12-25 18:35 +01:00, next run 2026-12-26 02:00 +01:00). Note that job-level state reflects the whole job and may include other VMs; the empty history for `vm-batch` specifically means this VM has not had its own successful backup yet, regardless of the job's overall status.

**Bottom line:** `vm-batch` is covered by policy, but there is no evidence it can be recovered — no successful primary backup, no copy, and no restore points exist for it.