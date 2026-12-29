**Backup policy for `vm‑db`**

| Job | Type | Schedule | Primary retention | GFS (Grandfather‑Father‑Son) / Long‑term retention |
|-----|------|----------|-------------------|---------------------------------------------------|
| **Production VM Backup** | Backup (primary) | Automatic daily run at **02:00 local time** – every day (Mon‑Sun) | Keep backups for **14 days** (Days‑based retention) | **GFS disabled** – no weekly, monthly, or yearly keep‑for settings |
| **Offsite Database Copy** | Backup Copy | **Immediate / Continuous** – copy runs as soon as a primary backup finishes | Keep the **most recent 7 restore points** (Restore‑Points‑based retention) | **GFS disabled** – no long‑term GFS schedule |

### What this means
* **Primary backups** (`Production VM Backup`) are taken once each night at 02:00 and are retained for two weeks. Because the GFS policy is turned off, no separate weekly, monthly, or yearly copies are created for long‑term storage.
* **Off‑site copies** (`Offsite Database Copy`) are created automatically whenever a primary backup completes, and the copy repository retains the last seven restore points. This job also does **not** have GFS enabled, so it does not generate additional long‑term weekly/monthly/yearly copies.

If you need a longer‑term GFS schedule (e.g., weekly for 4 weeks, monthly for 6 months, yearly for 2 years), a new GFS policy would have to be added to the relevant job(s).