**Backup‑policy coverage**

| Workload | Policy‑job | Job type | Enabled | Schedule | Retention | Repository |
|----------|------------|----------|---------|----------|-----------|------------|
| **vm‑batch** | Production VM Backup | Backup | ✅ enabled | Daily 02:00 (local) – every day | 14 days (by‑days) | LAB‑PRIMARY |

The backup‑policy query (`veeammcp_get_workload_backup_policy`) shows that **vm‑batch is a member of the “Production VM Backup” job**, which is enabled, runs automatically each night at 02:00, keeps points for 14 days and writes them to the *LAB‑PRIMARY* repository.  This is the *configuration evidence* that the VM is covered by a backup policy.

**Evidence of actual recoverability**

| Type of evidence | Result |
|------------------|--------|
| **Restore points** (`veeammcp_get_workload_restore_points`) | **None found** |
| **Backup history (attempts)** (`veeammcp_get_workload_backup_history`) | **No attempts recorded** |

Both queries returned empty lists, meaning that **no successful (or recorded) backup jobs have yet produced a restore point for vm‑batch**. Without a restore point, there is currently **no concrete evidence that a recovery can be performed**, even though the policy is in place.

**Summary**

* Yes – vm‑batch is included in an active backup job (Production VM Backup).  
* However – the system does not yet have any recorded restore points or backup attempts for this VM, so at this moment there is no proof that a recovery can be completed.  

If you need to verify that backups are actually running, you may want to:

1. Run a manual backup for the job (or wait for the next scheduled run).  
2. Re‑query the restore‑point list after the run to confirm a point was created.  

Only then will you have tangible evidence that the VM can be restored.