**VMs whose newest *online* restore‑point is > 24 h old (as of 2026‑12‑26 02:08 +01:00)**  

| VM name | Latest online restore point | Repository (online) | Age vs 2026‑12‑26 02:08 +01:00 |
|---------|-----------------------------|---------------------|-----------------------------------|
| **vm‑db** | 2026‑12‑25 02:06:18.865441 +01:00 (Increment) | LAB‑PRIMARY (online) | **~24 h 2 min** – older than 24 h |

*Explanation*:  
- vm‑db also has a newer point (2026‑12‑25 02:19:12 +01:00) on the **LAB‑OFFSITE** repository, but that repository is **offline** (`repository_online`: false). The newest **online** point is therefore the 02:06 increment, which is just over 24 h old, meeting the “more than 24 h” condition.

**VMs without any restore point**

| VM name |
|---------|
| vm‑batch |

*Explanation*: The call `veeammcp_get_workload_restore_points` for `vm‑batch` returned an empty list, indicating no restore points are recorded for this workload on the connected Veeam server.

**VMs that do *not* meet the “> 24 h on online repo” criterion**

| VM name | Latest online restore point | Age |
|---------|-----------------------------|-----|
| vm‑web | 2026‑12‑25 02:09:40.794018 +01:00 (Full) on LAB‑PRIMARY (online) | ~23 h 58 min (younger than 24 h) |

Only **vm‑db** satisfies the request; **vm‑batch** has no restore points at all.