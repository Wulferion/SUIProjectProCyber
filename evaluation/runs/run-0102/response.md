**Redundant backup status for `vm‑db`**

| Backup copy | Job type | Job name | Repository | Repository type / status | Retention policy |
|-------------|----------|----------|------------|---------------------------|------------------|
| **Primary** | **Backup** (regular backup) | **Production VM Backup** | **LAB‑PRIMARY** | WinLocal – **online** | Keep backups for **14 days** (retention type *Days*) |
| **Secondary** | **BackupCopy** (copy of the primary) | **Offsite Database Copy** | **LAB‑OFFSITE** | S3‑compatible – **offline** (online = false) | Keep **7 restore points** (retention type *RestorePoints*) |

### What this means
* `vm-db` is protected by **two distinct backup jobs**, providing redundancy.  
* The **primary backup** is created daily at 02:00 and stored locally in the **LAB‑PRIMARY** repository. Those points survive for 14 days regardless of the number of restore points.  
* The **secondary copy** is a **continuous backup copy** that replicates the primary points to the **LAB‑OFFSITE** repository. It retains the most recent **7 restore points**; older points are automatically removed.  
* The off‑site repository is currently **offline**, so new copies cannot be written until the repository becomes online again. Existing restore points (up to the 7‑point limit) remain available in the catalog, but recoverability depends on bringing the repository back online.

### Quick check
* **Primary repository** – `LAB‑PRIMARY` (2 TB capacity, ~35 % utilized, online).  
* **Secondary repository** – `LAB‑OFFSITE` (512 GB capacity, ~98 % utilized, offline).  

If you need to verify the current health of the off‑site repository or adjust retention, you’ll have to bring the repository online or modify the copy job’s settings.