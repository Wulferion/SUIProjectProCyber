**Backup configuration for `vm‑db`**

| Job | Type | Schedule | Retention (primary) | GFS (Grandfather‑Father‑Son) |
|-----|------|----------|---------------------|------------------------------|
| **Production VM Backup** | Backup (primary) | Daily, every day at **02:00** (local time) – runs automatically | Keep **14 days** (retention type = Days) | **Disabled** – no weekly, monthly or yearly GFS points are created |
| **Offsite Database Copy** | Backup Copy | **Continuous / Immediate** – copies are created as soon as a new primary restore point appears | Keep **7 restore points** (retention type = RestorePoints) | **Disabled** – no GFS retention for the copy job |

### What this means
* The VM `vm‑db` is backed up each night at 02:00. Those primary restore points are retained for two weeks.
* As soon as a primary point is created, a copy is sent to the off‑site repository (`LAB‑OFFSITE`). The copy repository retains the last 7 restore points, regardless of age.
* **Long‑term GFS retention (weekly, monthly, yearly)** is **not enabled** on either the primary backup job or the copy job, so no separate GFS archives are kept beyond the standard retention windows described above.