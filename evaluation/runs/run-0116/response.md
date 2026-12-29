**Repositories that are ≥ 80 % full or offline**

| Repository | Utilization | Online? | Free space |
|------------|-------------|---------|------------|
| **LAB‑OFFSITE** | **98.44 %** (504 GB used of 512 GB) | **Offline** | **8 GB** |
| LAB‑PRIMARY | 35.18 % (720.5 GB used of 2 TB) – *not* ≥ 80 % and it is online | – | 1 327.5 GB |

Only **LAB‑OFFSITE** meets the “> 80 % or offline” criteria.

---

### Jobs that could be impacted
| Job | Type | Repository used | Current status | Last result |
|-----|------|----------------|----------------|------------|
| **Offsite Database Copy** | Backup Copy | **LAB‑OFFSITE** | Stopped | Success (2026‑12‑25) |
| Production VM Backup | VSphere Backup | LAB‑PRIMARY | Running | Failed (2026‑12‑25) – *uses a healthy repo* |

The **Offsite Database Copy** job writes its copy data to **LAB‑OFFSITE**. Because that repository is offline and almost full, any copy attempts will fail or be queued, which can:

* Prevent new copy points from being created for the databases it backs up.  
* Cause retention‑policy deletions to be delayed (old copy points may remain until space frees up).  
* Potentially generate “repository unavailable” errors in job logs.

All workloads (VMs, databases, etc.) that are members of the **Offsite Database Copy** job are therefore at risk. The Veeam console can show the exact list of backup objects (workloads) attached to that job; they will be the ones that cannot be copied while the repo stays offline/over‑utilized.

---

### Free space remaining

* **LAB‑OFFSITE:** **8 GB** free (≈ 1.6 % of total capacity).  
* **LAB‑PRIMARY:** 1 327.5 GB free (≈ 64.8 % of total capacity).

---

#### What to do next
1. **Bring LAB‑OFFSITE online** (check network, storage, or S3‑compatible endpoint).  
2. **Free space** on LAB‑OFFSITE – delete unnecessary old copy points or expand the repository capacity.  
3. Verify the **Offsite Database Copy** job’s membership (list of VMs/databases) to confirm which workloads are dependent on this repository. You can retrieve that list with `veeammcp_get_workload_backup_policy` for any known workload name, or from the job’s “Backup objects” view in the Veeam console.

If you need the exact workload names attached to the *Offsite Database Copy* job, let me know a sample VM or database name and I can pull its backup‑policy details.