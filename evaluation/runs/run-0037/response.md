There are **4 recorded restore points** for `vm-db`.

- **Oldest:** `2026-12-22T02:08:24.502170+01:00` — **Full**, created by **Production VM Backup** (backup) on **LAB-PRIMARY**, which is **online**.
- **Newest:** `2026-12-25T02:19:12.164321+01:00` — **Full**, created by **Offsite Database Copy** (backup copy) on **LAB-OFFSITE**, which is **offline**.
- **Newest on an online repository:** `2026-12-25T02:06:18.865441+01:00` — **Increment**, created by **Production VM Backup** on **LAB-PRIMARY** (online).

All timestamps are UTC+01:00. The newest point is therefore a backup copy on an offline repository; the newest primary-backup point is on an online repository. Repository availability and recorded restore points do not by themselves prove recoverability.