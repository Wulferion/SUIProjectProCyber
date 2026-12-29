Yes—`vm-db` has **primary backups and a separate backup copy**, with recorded restore points in two different repositories. However, the secondary repository is currently **offline**, so the secondary copy should not be considered presently available.

| Role | Job | Type and schedule | Repository | Retention |
|---|---|---|---|---|
| **Primary** | **Production VM Backup** | Backup; enabled; daily at **02:00 job-local time**, every day | **LAB-PRIMARY** — WinLocal, online | **14 days**; GFS disabled |
| **Secondary** | **Offsite Database Copy** | Backup Copy; enabled; immediate/continuous | **LAB-OFFSITE** — S3-compatible, **offline** | **7 restore points**; GFS disabled |

### Recorded restore points

- **Primary:** 3 restore points; latest is an **increment** created **2026-12-25 02:06:18.865441 +01:00** on `LAB-PRIMARY`.
- **Secondary:** 1 restore point; a **full** created **2026-12-25 02:19:12.164321 +01:00** on `LAB-OFFSITE`.

**Operational caveat:** `LAB-OFFSITE` is offline and reports only **8 GB free of 512 GB** (98.44% utilized). The recorded secondary restore point demonstrates that a copy was created, but its advertised restore operations do not prove current recoverability.