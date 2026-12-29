**4 restore points** are recorded for `vm-db`: three from **Production VM Backup** and one from the **Offsite Database Copy** job.

| Point | Creation time | Type | Job | Repository | Repository state |
|---|---|---|---|---|---|
| **Oldest** | 2026-12-22 02:08:24.502170 **+01:00** | Full | Production VM Backup | LAB-PRIMARY | Online |
| **Newest overall** | 2026-12-25 02:19:12.164321 **+01:00** | Full | Offsite Database Copy | LAB-OFFSITE | **Offline** |
| **Newest on an online repository** | 2026-12-25 02:06:18.865441 **+01:00** | Increment | Production VM Backup | **LAB-PRIMARY** | **Online** |

The newest online-repository point has restore-point ID `50000000-0000-4000-8000-000000000003`.