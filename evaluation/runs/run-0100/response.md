**Yes – `vm‑db` is configured with redundant backups.**  

| Backup copy | Job type | Job name | Repository | Repository type | Online? | Retention policy |
|-------------|----------|----------|------------|----------------|---------|------------------|
| **Primary** | Backup (regular backup) | **Production VM Backup** | **LAB‑PRIMARY** | WinLocal (disk) | ✅ online | Keep for **14 days** (Retention‑by‑days) |
| **Secondary** | BackupCopy (copy of the primary) | **Offsite Database Copy** | **LAB‑OFFSITE** | S3‑compatible (object store) | ❌ offline | Keep **7 restore points** (Retention‑by‑restore‑points) |

### What this means
* The primary job runs daily at 02:00 and writes full VM backups to the local repository **LAB‑PRIMARY**. Those points are retained for 14 days.
* The secondary job continuously copies each new primary backup to the off‑site repository **LAB‑OFFSITE**. It retains the most recent 7 restore points, regardless of their age.
* Because two distinct repositories (local disk and off‑site object storage) are used, `vm-db` has redundant backup copies—one accessible locally and one stored remotely for disaster‑recovery purposes.