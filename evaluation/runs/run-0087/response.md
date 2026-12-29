**VMs that *do not* meet the 24‑hour RPO (as of 2026‑12‑26 03:00 +01:00)**  

| VM | Newest restore point **on an *online* repository** | Repository (online?) | Age of that point (relative to 2026‑12‑26 03:00 +01:00) |
|----|---------------------------------------------------|----------------------|----------------------------------------------------------|
| **vm‑db** | 2026‑12‑25 02:06:18 +01:00 (Incremental) | LAB‑PRIMARY – **online** | **23 h 53 min** old → **outside the 24‑h window** (the point is 41 min *before* the start of the 24‑h window) |
| **vm‑web** | 2026‑12‑25 02:09:40 +01:00 (Full) | LAB‑PRIMARY – **online** | **23 h 50 min** old → **outside the 24‑h window** |

*Ranking by age (oldest → newest):*  

1. **vm‑db** – newest online point at 02:06 on Dec 25 (oldest)  
2. **vm‑web** – newest online point at 02:09 on Dec 25 (newer than vm‑db but still older than 24 h)

---

### VMs with **no** restore point on an online repository  

| VM | Reason |
|----|--------|
| **vm‑batch** | No restore points were found at all (empty restore‑point list). |

---

### Summary  

- All known VMs (**vm‑db, vm‑web, vm‑batch**) miss the required 24‑hour Recovery Point Objective.  
- The two VMs that do have points store their newest points on the **LAB‑PRIMARY** repository, which is online, but the points are **just under 24 hours old**—they fall *outside* the required window because the 24‑hour period starts at 2026‑12‑25 03:00 +01:00.  
- **vm‑batch** has no backup points, so it clearly fails the RPO.  

You can verify the timestamps and repository status in the Veeam console or by re‑running the restore‑point queries for each VM.