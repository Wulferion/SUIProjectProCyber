**Backup‑policy comparison for `vm‑db` vs. `vm‑web`**

| Item | **vm‑db** | **vm‑web** |
|------|-----------|------------|
| **Primary backup job** (Production VM Backup) | • Schedule: daily 02:00 (local time), every day (Mon‑Sun) – *run automatically*<br>• Retention: **14 days** (type *Days*)<br>• Repository: **LAB‑PRIMARY** | • Schedule: daily 02:00 (local time), every day (Mon‑Sun) – *run automatically*<br>• Retention: **14 days** (type *Days*)<br>• Repository: **LAB‑PRIMARY** |
| **Copy/secondary job** | • **Offsite Database Copy** (type *BackupCopy*)<br>• Schedule: *Immediate* / *Continuous* (runs as soon as a backup is created)<br>• Retention: **7 restore points** (type *RestorePoints*)<br>• Repository: **LAB‑OFFSITE** | *None* – no secondary or copy job is configured for this workload. |
| **GFS (Grandfather‑Father‑Son) policy** | Disabled for both primary and copy jobs. | Disabled for the primary job. |
| **Job enabled status** | Both jobs are enabled. | Primary job is enabled. |
| **Unknown‑membership jobs** | None reported. | None reported. |

### What this means

* **Schedule** – Both VMs run the same primary backup each day at 02:00.  
* **Retention** – The primary backups for both VMs are kept for 14 days.  
* **Repository destination** – Primary backups for both go to the same repository, **LAB‑PRIMARY**.  
* **Additional protection for `vm‑db`** – It has an off‑site copy that continuously mirrors each primary backup, retains the last 7 restore points, and stores them in **LAB‑OFFSITE**. `vm‑web` has no such copy job.  

You can verify the details in the Veeam console under **Backup Policies** for each VM.