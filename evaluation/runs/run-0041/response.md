**Restore‑point summary for `vm-db`**

| # | Creation time (local) | Type | Job name | Repository | Online? |
|---|-----------------------|------|----------|------------|---------|
| 1 (oldest) | 2026‑12‑22 02:08:24 +01:00 | Full | Production VM Backup | LAB‑PRIMARY | ✅ |
| 2 | 2026‑12‑23 02:07:12 +01:00 | Increment | Production VM Backup | LAB‑PRIMARY | ✅ |
| 3 | 2026‑12‑25 02:06:18 +01:00 | Increment | Production VM Backup | LAB‑PRIMARY | ✅ |
| 4 (newest) | 2026‑12‑25 02:19:12 +01:00 | Full | Offsite Database Copy | LAB‑OFFSITE | ❌ (offline) |

**Answer**

* **Total restore points:** **4**  
* **Oldest point:** 2026‑12‑22 02:08:24 +01:00 (Full backup on repository **LAB‑PRIMARY**, online)  
* **Newest point:** 2026‑12‑25 02:19:12 +01:00 (Full backup on repository **LAB‑OFFSITE**, **offline**)  

**Newest restore point that resides on an online repository**

* **Creation time:** 2026‑12‑25 02:06:18 +01:00  
* **Type:** Increment  
* **Job:** Production VM Backup  
* **Repository:** **LAB‑PRIMARY** (online)  

So, while the very latest point (02:19) is stored on an offline repository, the most recent **online** restore point is the increment created at **02:06** on 25 Dec 2026.