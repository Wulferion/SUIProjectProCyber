As of **2026-12-26 03:00:00 +01:00**, the 24-hour RPO cutoff is **2026-12-25 03:00:00 +01:00**. Only **LAB-PRIMARY** is online in the repository snapshot; **LAB-OFFSITE** is offline.

### VMs with an online-repository point older than 24 hours
Ranked oldest first:

| Rank | VM | Newest point on an online repository | Repository | Age at reference time | RPO excess |
|---:|---|---|---|---:|---:|
| 1 | **vm-db** | 2026-12-25 02:06:18 +01:00 — Increment, `Production VM Backup` | LAB-PRIMARY | **24h 53m 41s** | 53m 41s |
| 2 | **vm-web** | 2026-12-25 02:09:40 +01:00 — Full, `Production VM Backup` | LAB-PRIMARY | **24h 50m 19s** | 50m 19s |

**vm-db** also has a newer copy point at **2026-12-25 02:19:12 +01:00**, but it resides on **LAB-OFFSITE**, which is offline, so it does not qualify for this ranking.

### VMs with no point on an online repository
- **vm-batch** — no restore points were returned by the connected Veeam server, so no recovery point within the RPO can be identified.

These results cover the three known VMs found on the connected server; recorded points and repository state do not themselves prove recoverability.