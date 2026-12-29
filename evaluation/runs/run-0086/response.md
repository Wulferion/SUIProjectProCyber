**VMS that do **not** meet a 24‑hour RPO (as of 2026‑12‑26 03:00 +01:00)**  

| VM name | Latest **online** restore‑point (UTC +01:00) | Age vs 03:00 26 Dec +01:00 | Repository (online?) |
|---------|--------------------------------------------|----------------------------|----------------------|
| **vm‑db** | 2026‑12‑25 02:06:18 +01:00 | **24 h 54 m** (≈ 24.9 h) | LAB‑PRIMARY (online) |
| **vm‑web**| 2026‑12‑25 02:09:40 +01:00 | **24 h 51 m** (≈ 24.85 h) | LAB‑PRIMARY (online) |

*Both points are **older than 24 hours**, so the RPO requirement is missed.*

---

### VMs with **no** online restore point at all  

| VM name | Note |
|---------|------|
| **vm‑batch** | No restore points recorded for this VM (empty restore‑point list). |

---

**How the ranking was derived**

1. Queried all workloads → found three VMs: `vm-db`, `vm-web`, `vm-batch`.  
2. Pulled restore‑point lists for each VM.  
3. Kept only points whose `repository_online` flag is `true`.  
4. Calculated the time difference between each latest online point and the reference time **2026‑12‑26 03:00 +01:00**.  
5. All VMs with an online point are older than 24 h, so they miss the RPO.  
6. Ranked those VMs by *age of the newest online point* (oldest first).  
7. Listed VMs that have **no** online point separately, as requested.