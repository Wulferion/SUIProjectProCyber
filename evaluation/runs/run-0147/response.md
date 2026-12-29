# Veeam Backup Report  
**Period:** 30 days ending 2026‑12‑26 02:08 +01:00  

---  

## 1. vm‑db  

| Item | Details |
|------|---------|
| **Primary backup attempts (started & finished in window)** | 4 |
| **Successful primary attempts** | 3 |
| **Failed primary attempts** | 1 |
| **Success rate** | **75 %** |
| **Latest online restore point** | 2026‑12‑25 02:06:18 +01:00 (Increment, stored on **LAB‑PRIMARY**) |
| **Age of latest online point** | 24 h 01 m 42 s – slightly beyond a 24‑hour RPO |
| **Total restore points (all repositories)** | 4 (1 Full, 3 Incrementals) |
| **Online repository** | **LAB‑PRIMARY** – 2 048 GB capacity, 1 327.5 GB free (35 % used) |
| **Offline repository** | **LAB‑OFFSITE** – offline, 8 GB free (98 % used) |

### 1.1 Backup‑attempt details (primary)

| Start (local) | End (local) | Job | Result | Type |
|---|---|---|---|---|
| 2026‑12‑22 02:01:04 | 2026‑12‑22 02:09:07 | Production VM Backup | Success | Primary |
| 2026‑12‑23 02:01:04 | 2026‑12‑23 02:08:10 | Production VM Backup | Success | Primary |
| 2026‑12‑25 02:01:04 | 2026‑12‑25 02:07:09 | Production VM Backup | Success | Primary |
| 2026‑12‑25 06:01:04 | 2026‑12‑25 06:04:06 | Production VM Backup | **Failed** – “Could not create VM snapshot” | Primary |

*(The 2026‑12‑25 18:36 backup is still **Working** and therefore not counted.)*

### 1.2 Restore‑point list (newest first)

| Creation time (local) | Type | Repository | Online? |
|---|---|---|---|
| 2026‑12‑25 02:06:18 | Increment | LAB‑PRIMARY | ✅ |
| 2026‑12‑23 02:07:12 | Increment | LAB‑PRIMARY | ✅ |
| 2026‑12‑22 02:08:24 | Full | LAB‑PRIMARY | ✅ |
| 2026‑12‑25 02:19:12 (Offsite copy) | Full | LAB‑OFFSITE | ❌ (offline) |

### 1.3 Current backup policy & schedule

| Job | Type | Schedule | Retention |
|---|---|---|---|
| **Production VM Backup** | Primary backup | Daily → 02:00 (local) – every day | Keep 14 days (by age) |
| **Offsite Database Copy** | Backup‑Copy (continuous) | **Immediate / Continuous** | Keep 7 restore‑points (by count) – stored in offline **LAB‑OFFSITE** |

---

## 2. vm‑web  

| Item | Details |
|------|---------|
| **Primary backup attempts (started & finished in window)** | 1 |
| **Successful primary attempts** | 1 |
| **Failed primary attempts** | 0 |
| **Success rate** | **100 %** |
| **Latest online restore point** | 2026‑12‑25 02:09:40 +01:00 (Full, stored on **LAB‑PRIMARY**) |
| **Age of latest online point** | 23 h 58 m 20 s – **within a 24‑hour RPO** |
| **Total restore points** | 1 (Full) |
| **Online repository** | **LAB‑PRIMARY** – 2 048 GB capacity, 1 327.5 GB free (35 % used) |

### 2.1 Backup‑attempt details (primary)

| Start (local) | End (local) | Job | Result | Type |
|---|---|---|---|---|
| 2026‑12‑25 02:02:03 | 2026‑12‑25 02:10:09 | Production VM Backup | Success | Primary |

### 2.2 Restore‑point list (newest first)

| Creation time (local) | Type | Repository | Online? |
|---|---|---|---|
| 2026‑12‑25 02:09:40 | Full | LAB‑PRIMARY | ✅ |

### 2.3 Current backup policy & schedule

| Job | Type | Schedule | Retention |
|---|---|---|---|
| **Production VM Backup** | Primary backup | Daily → 02:00 (local) – every day | Keep 14 days (by age) |

---

## 3. Key Observations  

* **Success‑rate** – vm‑db’s primary backup success rate (75 %) is lower than vm‑web’s (100 %) because of a snapshot‑creation failure on 2026‑12‑25.  
* **RPO compliance** – vm‑web meets a 24‑hour RPO; vm‑db misses it by ~2 minutes because the newest online point (02:06 on 25‑Dec) is just over 24 hours old at the report cut‑off.  
* **Repository health** – The primary repository (**LAB‑PRIMARY**) is online and has ample free space. The off‑site repository (**LAB‑OFFSITE**) is offline and almost full (98 % utilized), which may affect future copy‑job success.  
* **Retention** – Both VMs keep primary backups for 14 days, satisfying the current policy. The off‑site copy for vm‑db retains the last 7 restore points; with the repository offline, copy‑job health should be monitored.  

---  

*All timestamps are shown in the Veeam server’s local timezone (+01:00). The report reflects the data returned by the Veeam APIs at the time of the query.*