**Backup‑policy coverage**

| Workload | Policy‑membership | Job name | Job type | Enabled | Schedule | Retention | Repository |
|----------|-------------------|----------|----------|---------|----------|-----------|------------|
| vm‑batch | **Member** | Production VM Backup | Backup | ✅ Yes | Daily at 02:00 (every day) | 14 days (by‑days) | LAB‑PRIMARY |

*The “Backup‑policy” call returned the *Production VM Backup* job with vm‑batch listed under its `jobs` array, confirming that the VM is currently configured to be backed up.*

---

**Evidence of recoverability**

* Restore points → `veeammcp_get_workload_restore_points` returned an **empty list** – no recorded restore points exist for vm‑batch.  
* Backup history → `veeammcp_get_workload_backup_history` also returned an **empty list** – no backup attempts (successful or failed) are recorded for this VM.

**What this means**

- The VM **is covered by a backup policy**, but at the moment there are **no successful backups** (or any backup attempts) for *vm‑batch* in the Veeam database.  
- Without a restore point, Veeam currently has **no data to recover** for this workload.

If you expect recent backups, you may want to:

1. Verify that the *Production VM Backup* job has run successfully (e.g., check the job’s recent run status).  
2. Ensure the VM was included in the job’s selection at the time of the run.  
3. Trigger a manual backup of vm‑batch to create the first restore point.

Let me know if you’d like to inspect the current state of the *Production VM Backup* job or run a manual backup for this VM.