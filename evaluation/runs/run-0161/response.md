**Result (as of 2026‑12‑26 02:08 +01:00)**  

| VM | Newest restore‑point (online repo) | Repository | Creation time (UTC+1) | Age vs 02:08 +01:00 | Meets > 24 h? |
|----|-----------------------------------|------------|-----------------------|----------------------|--------------|
| **vm‑db** | Increment‑type point # 50000000‑…‑003 | **LAB‑PRIMARY** (online) | 2026‑12‑25 02:06:18.865441 +01:00 | **24 h 02 min** | **Yes** |
| vm‑web | Full‑type point # 50000000‑…‑005 | LAB‑PRIMARY (online) | 2026‑12‑25 02:09:40.794018 +01:00 | 23 h 58 min | No (‑24 h) |
| vm‑batch | *No restore points recorded* | – | – | – | No restore point |

### Summary
- **VMs whose newest restore point resides on an **online** repository and is **more than 24 hours old**: **`vm-db`** (latest point at 02:06 on 2026‑12‑25).
- **VMs without any recorded restore point**: **`vm-batch`**.
- `vm-web` does have a recent point on an online repo, but it is **younger than 24 hours**, so it does **not** meet the criteria.

*All data are taken from the Veeam backup server at the requested reference time; no other VMs are known in the environment.*