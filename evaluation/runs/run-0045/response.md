`vm-db` has **4 recorded restore points** (3 from the primary backup job "Production VM Backup", 1 from the copy job "Offsite Database Copy").

| # | Created (UTC+01:00) | Type | Job | Repository | Repo online |
|---|---|---|---|---|---|
| Newest | 2026-12-25 02:19 | Full | Offsite Database Copy (copy) | LAB-OFFSITE | ❌ offline |
| 2 | 2026-12-25 02:06 | Increment | Production VM Backup | LAB-PRIMARY | ✅ online |
| 3 | 2026-12-23 02:07 | Increment | Production VM Backup | LAB-PRIMARY | ✅ online |
| Oldest | 2026-12-22 02:08 | Full | Production VM Backup | LAB-PRIMARY | ✅ online |

**Answers:**
- **Oldest restore point:** 2026-12-22 02:08:24 (+01:00), Full backup by "Production VM Backup" on LAB-PRIMARY.
- **Newest restore point:** 2026-12-25 02:19:12 (+01:00), Full backup created by the copy job "Offsite Database Copy" — but it sits on **LAB-OFFSITE, which is currently offline** (and nearly full at 98.4% utilization), so it is not currently reachable.
- **Newest point on an online repository:** the **2026-12-25 02:06:18 (+01:00) Increment** from "Production VM Backup" on **LAB-PRIMARY** (online, 35.2% utilized). This is the most recent point you could restore from right now.

Note: allowed operations are advertised for all four points, but that doesn't guarantee a successful restore — the offsite point in particular can't be used while LAB-OFFSITE is offline.