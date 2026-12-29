## Veeam Backup Report  
**Period:** 30 days ending **26 Dec 2026 02:08 +01:00** (window = 26 Nov 2026 02:08 +01:00 → 26 Dec 2026 02:08 +01:00)  

---

### 1. VM `vm-db`  

| Item | Details |
|------|---------|
| **Primary backup attempts (started & finished in window)** | 4 attempts |
| **Successes** | 3 |
| **Failures** | 1 |
| **Success rate** | **75 %** |
| **Recovery points (all types)** | 4 points (Full + 3 Increments) |
| **Newest online restore point** | **02 Dec 2026 02:06:18 +01:00** (Increment, repository **LAB‑PRIMARY**, online) |
| **24‑hour RPO** | **≈ 24 h 1 m 42 s** (newest online point is ≈ 24 h + 1 m after window end → just past the 24‑h target) |
| **Current primary‑job schedule** | **Daily 02:00 +01:00** (every day) – job **Production VM Backup** (enabled) |
| **Primary‑job retention** | **14 days** (Days‑based policy) |
| **Copy‑job schedule** | **Continuous (Immediate)** – job **Offsite Database Copy** (enabled) |
| **Copy‑job retention** | **7 restore points** |
| **Repositories used** | • **LAB‑PRIMARY** (ID 4000…0001) – **online**  <br>• **LAB‑OFFSITE** (ID 4000…0002) – **offline** |

#### Backup‑attempt details (primary only)

| Start (local) | End (local) | Result | Session ID | Job |
|---------------|-------------|--------|------------|-----|
| 25 Dec 2026 06:01:04 | 06:04:06 | **Failed** (snapshot error) | 7000…0005 | Production VM Backup |
| 25 Dec 2026 02:01:04 | 02:07:09 | **Success** | 7000…0003 | Production VM Backup |
| 23 Dec 2026 02:01:04 | 02:08:10 | **Success** | 7000…0004 | Production VM Backup |
| 22 Dec 2026 02:01:04 | 02:09:07 | **Success** | 7000…0001 | Production VM Backup |

*The in‑progress attempt that started 25 Dec 2026 18:36 is **working** and therefore excluded from the success‑rate calculation.*

---

### 2. VM `vm-web`  

| Item | Details |
|------|---------|
| **Primary backup attempts (started & finished in window)** | 1 attempt |
| **Successes** | 1 |
| **Failures** | 0 |
| **Success rate** | **100 %** |
| **Recovery points** | 1 point (Full) |
| **Newest online restore point** | **25 Dec 2026 02:09:40 +01:00** (Full, repository **LAB‑PRIMARY**, online) |
| **24‑hour RPO** | **≈ 23 h 58 m 20 s** (within the 24‑h target) |
| **Current primary‑job schedule** | **Daily 02:00 +01:00** (every day) – job **Production VM Backup** (enabled) |
| **Primary‑job retention** | **14 days** (Days‑based policy) |
| **Repositories used** | • **LAB‑PRIMARY** (ID 4000…0001) – **online** |

#### Backup‑attempt detail (primary)

| Start (local) | End (local) | Result | Session ID | Job |
|---------------|-------------|--------|------------|-----|
| 25 Dec 2026 02:02:03 | 02:10:09 | **Success** | 7000…0003 | Production VM Backup |

---

### 3. Repository Snapshot (as of the query)

| Repository | ID | Online? |
|------------|----|----------|
| **LAB‑PRIMARY** | 4000…0001 | **Yes** |
| **LAB‑OFFSITE** | 4000…0002 | **No** |

*The off‑site repository is currently offline, so its restore points (e.g., the full copy of *vm‑db* on 25 Dec 2026 02:19) are **not** usable for an immediate restore.*

---

## Summary Insights  

* **Success rates** – `vm-db` fell to 75 % because of a snapshot‑creation failure on 25 Dec 2026; `vm-web` achieved 100 % success.  
* **RPO compliance** – `vm-web` meets the 24‑hour RPO (≈ 23 h 58 m), while `vm-db` is just beyond the target (≈ 24 h 1 m). The short miss is caused by the most recent successful primary point being at 02:06 on 25 Dec, not the 02:09 copy (which lives on an offline repository).  
* **Retention** – Both VMs keep primary backups for 14 days; the off‑site copy of `vm-db` retains the last 7 restore points, but its repository is offline.  
* **Action recommendations**  
  1. Investigate the snapshot‑creation error on `vm-db` (failed attempt 06:01 → 06:04 Dec 25).  
  2. Bring the **LAB‑OFFSITE** repository back online or adjust copy‑job to a currently online repository to guarantee a second‑site recovery point within the 24‑h window.  
  3. Verify that the daily 02:00 primary backup schedule continues to run without gaps; consider adding a secondary primary window (e.g., 02:30) as a safety net for `vm-db`.  

---  

*All timestamps are shown in the local **+01:00** time zone as returned by Veeam. The report reflects only data returned by the Veeam management server at the time of the query.*