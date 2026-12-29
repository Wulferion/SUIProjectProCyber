**Backup‑policy comparison for the two VMs**

| Item | **vm‑db** | **vm‑web** |
|------|-----------|------------|
| **Primary backup job** | **Production VM Backup** (type **Backup**) | **Production VM Backup** (type **Backup**) |
| Schedule (primary) | Daily, **02:00** (every day of the week) – *runAutomatically* true | Daily, **02:00** (every day of the week) – *runAutomatically* true |
| Retention (primary) | **Days‑based**, keep **14 days** of restore points | **Days‑based**, keep **14 days** of restore points |
| Repository (primary) | **LAB‑PRIMARY** (ID `40000000-0000-4000-8000-000000000001`) | **LAB‑PRIMARY** (same repository) |
| **Secondary (copy) job** | **Offsite Database Copy** (type **BackupCopy**) – continuous copy | *None* (no copy job configured) |
| Schedule (copy) | **Immediate / Continuous** – as soon as a restore point is created it is copied | – |
| Retention (copy) | **Restore‑point‑based**, keep **7** points | – |
| Repository (copy) | **LAB‑OFFSITE** (ID `40000000-0000-4000-8000-000000000002`) | – |

### What the data tells us

* **Schedules** – Both VMs use the same daily primary backup schedule (02:00 every day). Only *vm‑db* has an additional continuous copy job; *vm‑web* has no secondary copy job.
* **Retention policies** – The primary backups for both VMs retain restore points for 14 days. The copy job for *vm‑db* retains the last 7 restore points (restore‑point‑based), whereas *vm‑web* has no copy retention to compare.
* **Repository destinations** – Primary backups for both VMs go to the same repository **LAB‑PRIMARY**. *vm‑db* also writes its copy to a second repository **LAB‑OFFSITE**; *vm‑web* does not write to any other repository.

If you need the exact job IDs or want to inspect the current state (running, stopped, etc.) of any of these jobs, let me know and I can pull the job status or repository health details.