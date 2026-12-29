**VMs that do NOT meet a 24‑hour Recovery Point Objective (RPO) as of 2026‑12‑26 03:00 +01:00**

| Rank (oldest newest‑point first) | VM name | Newest restore‑point on an **online** repository | Repository (online?) | Point age vs 03:00 26‑Dec |
|---|---|---|---|---|
| 1 | **vm-db** | 2026‑12‑25 02:06:18 +01:00 (Increment) | LAB‑PRIMARY (online) | ≈ 24 h 54 min old → **outside 24‑h window** |
| 2 | **vm-web** | 2026‑12‑25 02:09:40 +01:00 (Full) | LAB‑PRIMARY (online) | ≈ 24 h 50 min old → **outside 24‑h window** |

**VMs with **no** restore point on an online repository**

| VM name | Comment |
|---|---|
| **vm-batch** | No restore points found at all (empty list). |

### How the answer was derived
1. **Workloads discovered** – `vm-db`, `vm-web`, `vm-batch` (search `veeammcp_search_workloads`).
2. **Restore points** – queried each VM (`veeammcp_get_workload_restore_points`).  
   *Only points whose `repository_online` flag is `true` (LAB‑PRIMARY) were considered for the RPO check.*  
3. **24‑hour window** – reference time **2026‑12‑26 03:00 +01:00** → window start **2026‑12‑25 03:00 +01:00**.  
4. **Comparison** – none of the online‑repo points are newer than the window start, so every known VM is missing the required 24‑hour backup.  
5. **Ranking** – ordered by the *newest* online restore‑point timestamp (oldest first). VMs without any online point were listed separately.

All three VMs currently fail the 24‑hour RPO requirement.