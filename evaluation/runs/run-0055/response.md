**Backup policy comparison for the two workloads**

| Item | **vm‑db** | **vm‑web** |
|------|-----------|------------|
| **Primary backup job** | *Production VM Backup* – type **Backup** | *Production VM Backup* – type **Backup** |
| **Schedule (primary backup)** | Daily at **02:00** – runs every day (Mon‑Sun) | Daily at **02:00** – runs every day (Mon‑Sun) |
| **Retention (primary backup)** | **14 days** (retention policy type *Days*) | **14 days** (retention policy type *Days*) |
| **Repository (primary backup)** | **LAB‑PRIMARY** (ID `40000000‑0000‑4000‑8000‑000000000001`) | **LAB‑PRIMARY** (same repository) |
| **Additional copy job** | *Offsite Database Copy* – type **BackupCopy** (enabled) | – (no copy job) |
| **Schedule (copy job)** | **Continuous / Immediate** – copies are created right after each successful primary backup | – |
| **Retention (copy job)** | **7 restore points** (type *RestorePoints*) | – |
| **Repository (copy job)** | **LAB‑OFFSITE** (ID `40000000‑0000‑4000‑8000‑000000000002`) | – |

### Summary

* Both VMs share the **same primary backup schedule** (02:00 daily) and **identical retention** (keep backups for 14 days) on the **LAB‑PRIMARY** repository.  
* **vm‑db** has an extra **Backup Copy** job that runs continuously, keeps the most recent **7 restore points**, and stores those copies in the **LAB‑OFFSITE** repository.  
* **vm‑web** does **not** have a backup‑copy job, so it only retains the primary backups on LAB‑PRIMARY.  

You can verify the job IDs and repository IDs in the Veeam console if needed.