## Veeam Backup Report  
**Workloads:** `vm-db` & `vm‑web`  
**Reporting period:** 30 days ending 2026‑12‑26 02:08 +01:00 (window 2026‑11‑26 02:08 → 2026‑12‑26 02:08)  

---  

### 1.  Backup‑attempt success rate (primary jobs only)

| Workload | Primary attempts (started & finished in window) | Successful | Failed | Success % |
|----------|-----------------------------------------------|------------|--------|----------|
| **vm‑db** | 5 <br>• 2026‑12‑22 02:01 – 02:09 (Success) <br>• 2026‑12‑23 02:01 – 02:08 (Success) <br>• 2026‑12‑25 02:01 – 02:07 (Success) <br>• 2026‑12‑25 06:01 – 06:04 (Failed – snapshot error)<br>• 2026‑12‑25 18:36 – *in‑progress* (excluded – no end time) | 4 | 1 | **80 %** |
| **vm‑web**| 1 <br>• 2026‑12‑25 02:02 – 02:10 (Success) | 1 | 0 | **100 %** |

*Only attempts whose **start** and **end** timestamps fall inside the 30‑day window are counted. Ongoing sessions (no end time) are omitted from the success‑rate calculation.*

---  

### 2.  Recovery points (restore points)  

| Workload | Total restore points (newest → oldest) | Newest point (repo / online?) | Creation time | Age at report time* |
|----------|----------------------------------------|-------------------------------|---------------|---------------------|
| **vm‑db** | 4 <br>• #4 Full (Offsite) — LAB‑OFFSITE (offline) <br>• #3 Increment — LAB‑PRIMARY (online) <br>• #2 Increment — LAB‑PRIMARY (online) <br>• #1 Full — LAB‑PRIMARY (online) | **#3** – LAB‑PRIMARY (online) | 2026‑12‑25 02:06:18 +01:00 | **24 h 2 min** |
| **vm‑web**| 1 <br>• #5 Full — LAB‑PRIMARY (online) | **#5** – LAB‑PRIMARY (online) | 2026‑12‑25 02:09:40 +01:00 | **23 h 58 min** |

\*Age = difference between the reference time (2026‑12‑26 02:08 +01:00) and the point’s creation time.  

---  

### 3.  Current backup schedules & retention policies  

| Workload | Job | Type | Schedule | Retention |
|----------|-----|------|----------|-----------|
| **vm‑db** | Production VM Backup | Primary | Daily 02:00 (local time) – every day | 14 days (by age) |
| | Offsite Database Copy | Copy | **Immediate / Continuous** (runs as soon as a primary point is created) | 7 restore points |
| **vm‑web**| Production VM Backup | Primary | Daily 02:00 (local time) – every day | 14 days (by age) |

*All jobs are currently **enabled**.*

---  

### 4.  24‑hour RPO (Recovery‑Point Objective) check  

| Workload | Newest **online** restore point | Age vs. 24‑h target | Verdict |
|----------|--------------------------------|----------------------|---------|
| **vm‑db** | 2026‑12‑25 02:06:18 (LAB‑PRIMARY) | 24 h 2 min (slightly older than 24 h) | **Missed** by ~2 min |
| **vm‑web**| 2026‑12‑25 02:09:40 (LAB‑PRIMARY) | 23 h 58 min (within 24 h) | **Met** |

*The RPO comparison uses the newest restore point that resides on a repository reported **online** in the latest repository snapshot (LAB‑PRIMARY). The off‑site repository (LAB‑OFFSITE) is offline, so its newer point cannot be considered for RPO.*

---  

### 5.  Repository status (snapshot)

| Repository | Type | Capacity (GB) | Used (GB) | Free (GB) | Online? |
|------------|------|---------------|----------|-----------|---------|
| **LAB‑PRIMARY** | WinLocal | 2048.0 | 720.5 | 1327.5 | **Yes** |
| **LAB‑OFFSITE** | S3‑compatible | 512.0 | 504.0 | 8.0 | **No** |

---  

### 6.  Summary & Recommendations  

| Workload | Success % | RPO (24 h) | Remarks |
|----------|-----------|------------|---------|
| **vm‑db** | 80 % (1 fail – snapshot error) | **Missed** by ~2 min (latest online point just outside 24 h) | • Investigate the snapshot‑creation failure on 2026‑12‑25 06:01. <br>• Verify whether the off‑site repository can be brought online to use its newer point. <br>• Consider adjusting the copy‑job schedule or adding an additional primary window to guarantee a point ≤ 24 h. |
| **vm‑web**| 100 % (single successful run) | **Met** (23 h 58 min) | • No issues detected. <br>• Continue monitoring the daily job; keep the repository online. |

*All schedules are daily at 02:00, matching the retention window of 14 days, so points older than 14 days will be pruned automatically.*  

---  

*Report generated from Veeam‑MCP data; timestamps include the original +01:00 offset.*