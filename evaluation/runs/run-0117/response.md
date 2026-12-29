**Repositories ≥ 80 % utilized or offline**

| Repository | Utilization | Online? | Free space |
|------------|-------------|---------|------------|
| **LAB‑OFFSITE** | **98.44 %** | **Offline** | **8 GB** |
| LAB‑PRIMARY | 35.18 % | Online | 1 327.5 GB |

**What’s at risk**

| Job (ID) | Job type | Repository used | Current job state | Why it could be affected |
|----------|----------|----------------|-------------------|---------------------------|
| **Offsite Database Copy** (30000000‑0000‑4000‑8000‑000000000002) | Backup Copy | LAB‑OFFSITE | **Stopped** – last run succeeded but repository is offline and > 80 % full | The copy job can no longer write new restore points to the off‑site repository. As capacity is almost exhausted (only 8 GB free) any further copy attempts will fail until space is freed or the repo is brought online. |
| **Production VM Backup** (30000000‑0000‑4000‑8000‑000000000001) | Primary backup | LAB‑PRIMARY | Running (last run failed, but repository is healthy) | This job **writes** to LAB‑PRIMARY, not to the problem repo, so its own backups are not directly blocked. However its **off‑site copy** is the job above; therefore the primary‑to‑off‑site replication is at risk. |

**Workloads that could be impacted**

The *Offsite Database Copy* job is configured as a **copy** of the **Production VM Backup** job:

* **Source** – the whole *Production VM Backup* job (all VMs that the primary job backs up).  
* **Exclusions** – two VMs are explicitly excluded from the copy:

| VM name | Object ID | Size |
|---------|-----------|------|
| **vm‑web** | vm‑1202 | 20 GB |
| **vm‑batch** | vm‑1203 | 40 GB |

> **All other VMs that belong to the *Production VM Backup* job** will be affected because their off‑site restore points cannot be written to the full/offline LAB‑OFFSITE repository.  
> (The exact list of those VMs isn’t in the current job configuration; it is whatever is selected in the *Production VM Backup* job.)

**Summary of free space**

* **LAB‑OFFSITE** – only **8 GB** free (98.44 % used) and currently **offline** → any further copy activity will fail.
* **LAB‑PRIMARY** – plenty of capacity (1 327.5 GB free, 35 % used) → primary backups are safe.

**Actionable take‑aways**

1. **Bring LAB‑OFFSITE online** (restore connectivity or fix the S3‑compatible storage issue).  
2. **Free or expand space** on LAB‑OFFSITE (e.g., delete old restore points, increase bucket quota, or add additional capacity).  
3. **Validate the *Production VM Backup* job’s VM list** to know exactly which workloads rely on the off‑site copy, then prioritise those for protection.  

Until the off‑site repository is back online and has sufficient free space, the off‑site copies of all workloads (except the two excluded VMs) are at risk of missing a backup copy.