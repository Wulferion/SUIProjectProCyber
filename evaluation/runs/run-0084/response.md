I’ll compare each known VM’s newest restore point created by **2026-12-26 03:00 +01:00** against the snapshot’s online repositories, then rank any points older than 24 hours and separate VMs with no qualifying point.
## VMs missing the 24-hour RPO

Reference time: **2026-12-26 03:00:00 +01:00**  
Latest acceptable point: **2026-12-25 03:00:00 +01:00**

Only **LAB-PRIMARY** is online in the repository snapshot. **LAB-OFFSITE** is offline, so its points are excluded.

| Rank | VM | Newest point on an online repository | Job / point type | Repository | Age at reference time | RPO exceeded by |
|---:|---|---|---|---|---:|---:|
| 1 | **vm-db** | 2026-12-25 02:06:18.865441 +01:00 | Production VM Backup / Increment | LAB-PRIMARY | 24h 53m 41s | 53m 41s |
| 2 | **vm-web** | 2026-12-25 02:09:40.794018 +01:00 | Production VM Backup / Full | LAB-PRIMARY | 24h 50m 19s | 50m 19s |

**vm-db** also has a newer backup-copy point at **2026-12-25 02:19:12.164321 +01:00**, from **Offsite Database Copy**, but it resides on offline **LAB-OFFSITE** and therefore does not qualify.

## No qualifying online point

| VM | Finding |
|---|---|
| **vm-batch** | No recorded restore points were returned, so it has no newest point on an online repository. |

This evaluates recorded restore-point creation times against repository state; it does not establish that a restore would succeed.