**Repositories that are ≥ 80 % utilized or offline**

| Repository | Capacity (GB) | Used (GB) | Free (GB) | Utilization | Online? |
|------------|---------------|----------|-----------|-------------|---------|
| **LAB‑OFFSITE** | 512 | 504 | **8** | **98 %** | **Offline** |
| LAB‑PRIMARY | 2048 | 720.5 | 1327.5 | 35 % | Online |

**Why LAB‑OFFSITE matters**

* It is the only repository that is both **offline** and **> 80 % full** (98 % utilization, only 8 GB free).

**Jobs that depend on the problematic repository**

| Job | Type | Current Status | Last Result | Repository | Impact |
|-----|------|----------------|------------|------------|--------|
| **Offsite Database Copy** (`30000000‑0000‑4000‑8000‑000000000002`) | BackupCopy | Stopped | Success (last run 2026‑12‑25) | LAB‑OFFSITE | Cannot write new copy points; any attempt will fail or be queued until the repository is back online and has space. |

**Workloads (VMs) that could be affected**

The copy job is a *copy* of the **Production VM Backup** job and explicitly **excludes** two VMs:

* **Excluded (not copied)**: `vm-web`, `vm-batch`
* **Included (copied)**: all other VMs in the source job – the only remaining VM is **`vm-db`** (size ≈ 100 GB).

Therefore, **`vm-db`** is the workload whose off‑site backup copy may be disrupted because the target repository is offline and out of space.

**Remaining free space on the at‑risk repository**

* **LAB‑OFFSITE:** 8 GB free (≈ 1.6 % of capacity). Any additional copy data will likely exceed this remaining space.

---

### Summary

* **LAB‑OFFSITE** is both offline and > 80 % full (98 % used, only 8 GB free).  
* The **Offsite Database Copy** job writes to this repository, so it is currently unable to create new copy restore points.  
* The only workload that relies on that copy job is **`vm-db`** (the other VMs are excluded).  
* Until the repository is brought back online **and** storage is expanded or old copy points are pruned, off‑site copies for `vm-db` will remain unavailable.