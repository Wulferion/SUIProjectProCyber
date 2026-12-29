**Backup‑policy coverage**

| Workload | Policy / Job | Job type | Enabled | Schedule (local time) | Retention | Repository |
|----------|--------------|----------|---------|-----------------------|-----------|------------|
| **vm‑batch** | *Production VM Backup* | Backup | ✅ | Daily 02:00 (local) – every day of the week | 14 days (by‑days) | LAB‑PRIMARY |

The `vm‑batch` VM is listed in the **Production VM Backup** job, which is enabled and scheduled to run every night at 02:00. This confirms that the VM is **included in a backup policy** (the job’s configuration and retention settings are the policy evidence).

**Evidence of actual recoverability**

| Data source | Result for **vm‑batch** |
|-------------|--------------------------|
| **Restore points** (`veeammcp_get_workload_restore_points`) | *None found* |
| **Backup history** (`veeammcp_get_workload_backup_history`) | *No recorded attempts* |

Both the restore‑point list and the backup‑history list are empty, meaning that **no successful backup attempts have been recorded for this VM**. While the configuration shows that the VM should be backed up, the platform does not have any existing restore points to draw from.

**Conclusion**

- **Policy coverage:** Yes – `vm‑batch` is covered by the *Production VM Backup* job (enabled, scheduled daily, 14‑day retention, stored on repository **LAB‑PRIMARY**).  
- **Recoverability evidence:** None yet. There are no restore points or backup‑history entries, so at this moment the system cannot demonstrate that `vm‑batch` can be restored. A successful backup would need to run (or be rerun) before a restore point appears.