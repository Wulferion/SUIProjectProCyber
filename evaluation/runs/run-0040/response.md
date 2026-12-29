**Restore‑point summary for `vm‑db`**

| # | Restore‑point ID | Creation time (local) | Type | Job | Repository | Online? |
|---|------------------|-----------------------|------|-----|------------|---------|
| **1 (newest)** | 50000000‑0000‑4000‑8000‑000000000004 | 2026‑12‑25 02:19:12 +01:00 | Full | Offsite Database Copy (BackupCopy) | **LAB‑OFFSITE** (offline) |
| **2** | 50000000‑0000‑4000‑8000‑000000000003 | 2026‑12‑25 02:06:18 +01:00 | Increment | Production VM Backup (Backup) | **LAB‑PRIMARY** (online) |
| **3** | 50000000‑0000‑4000‑8000‑000000000002 | 2026‑12‑23 02:07:12 +01:00 | Increment | Production VM Backup (Backup) | **LAB‑PRIMARY** (online) |
| **4 (oldest)** | 50000000‑0000‑4000‑8000‑000000000001 | 2026‑12‑22 02:08:24 +01:00 | Full | Production VM Backup (Backup) | **LAB‑PRIMARY** (online) |

**Answer**

- **Number of restore points:** **4**
- **Oldest restore point:** ID `50000000‑0000‑4000‑8000‑000000000001` created on **2026‑12‑22 02:08:24** (Full backup on the online repository **LAB‑PRIMARY**).
- **Newest restore point:** ID `50000000‑0000‑4000‑8000‑000000000004` created on **2026‑12‑25 02:19:12** (Full backup on the **offline** repository **LAB‑OFFSITE**).

**Newest restore point that resides on an online repository**

- ID `50000000‑0000‑4000‑8000‑000000000003` (Incremental), created on **2026‑12‑25 02:06:18**, stored in the **LAB‑PRIMARY** repository, which is currently **online**.