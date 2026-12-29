**Restore‑point summary for `vm-db`**

| # | Restore‑point ID | Creation time (UTC+1) | Type | Repository | Online? |
|---|------------------|-----------------------|------|------------|---------|
| **1** (newest) | 50000000-0000-4000-8000-000000000004 | 2026‑12‑25 02:19:12.164321 | Full (copy) | LAB‑OFFSITE | **No** |
| **2** (newest **online**) | 50000000-0000-4000-8000-000000000003 | 2026‑12‑25 02:06:18.865441 | Increment | LAB‑PRIMARY | **Yes** |
| 3 | 50000000-0000-4000-8000-000000000002 | 2026‑12‑23 02:07:12.412650 | Increment | LAB‑PRIMARY | Yes |
| **4** (oldest) | 50000000-0000-4000-8000-000000000001 | 2026‑12‑22 02:08:24.502170 | Full | LAB‑PRIMARY | Yes |

**Answer**

* **Total restore points:** **4**  
* **Oldest restore point:** 2026‑12‑22 02:08:24.502170 (Full backup on the online repository **LAB‑PRIMARY**)  
* **Newest restore point overall:** 2026‑12‑25 02:19:12.164321 (Full copy on the offline repository **LAB‑OFFSITE**)  
* **Newest restore point on an online repository:** 2026‑12‑25 02:06:18.865441 (Incremental backup on the online repository **LAB‑PRIMARY**)  

You can verify these points by checking the restore‑point list for `vm-db` in Veeam Backup & Replication; the `repository_online` flag indicates whether the repository is currently reachable.