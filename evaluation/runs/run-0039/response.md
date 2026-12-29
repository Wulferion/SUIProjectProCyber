`vm-db` has **4 recorded restore points**: 3 from the primary backup and 1 offsite copy.

| Point | Creation time | Type | Job | Repository | Repository state |
|---|---|---|---|---|---|
| **Oldest** | **2026-12-22 02:08:24.502170 +01:00** | Full | Production VM Backup | LAB-PRIMARY | Online |
| **Newest overall** | **2026-12-25 02:19:12.164321 +01:00** | Full | Offsite Database Copy | LAB-OFFSITE | **Offline** |
| **Newest on an online repository** | **2026-12-25 02:06:18.865441 +01:00** | Increment | Production VM Backup | **LAB-PRIMARY** | **Online** |

Thus, the newest point on an online repository is restore point ID `50000000-0000-4000-8000-000000000003`. Repository availability alone does not guarantee that a restore will succeed.