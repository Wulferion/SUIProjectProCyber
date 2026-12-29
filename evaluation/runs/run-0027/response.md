**Backup policy for `vm-db`**

| Job | Type | Schedule | Retention | GFS (Grandfather‑Father‑Son) |
|-----|------|----------|-----------|------------------------------|
| **Production VM Backup** | Primary backup | Daily, every day at **02:00** (local time) – run automatically | Keep for **14 days** (simple “Days” retention) | **Disabled** – no weekly, monthly, or yearly GFS points are created |
| **Offsite Database Copy** | Backup‑copy (replica) | **Continuous / Immediate** – copies are created as soon as a new primary backup point exists | Keep **7 restore points** (retention by count) | **Disabled** – GFS not applied to the copy job |

### What this means
* The primary backup of `vm-db` runs **once each night at 02:00**, retaining each restore point for 14 days. No long‑term (weekly, monthly, yearly) GFS points are configured, so after 14 days the points are removed.
* The off‑site copy job mirrors the primary backups continuously and retains the **last 7 restore points**. It also does **not** create any GFS points.

**Bottom line:** `vm-db` has daily backups with a 14‑day retention window, and an off‑site copy that keeps the most recent 7 points. No GFS (weekly/monthly/yearly) retention is enabled for either job.