**Latest *completed* backup attempt (any kind)**  
| Time (UTC+1) | Job | Type | Result | Details |
|--------------|-----|------|--------|---------|
| **2026‑12‑25 02:12:26 – 02:20:17** | `Offsite Database Copy` (job `30000000‑0000‑4000‑8000‑000000000002`) | **Backup Copy** (full) | **Success** | Created restore point **`50000000‑0000‑4000‑8000‑000000000004`** in repository **LAB‑OFFSITE** (repo is currently offline). No errors were reported. |

**Last successful *primary* backup**  
| Time (UTC+1) | Job | Type | Result | Restore‑point ID |
|--------------|-----|------|--------|------------------|
| **2026‑12‑25 02:01:04 – 02:07:09** | `Production VM Backup` (job `30000000‑0000‑4000‑8000‑000000000001`) | **Primary backup** (incremental) | **Success** | `50000000‑0000‑4000‑8000‑000000000003` (repository **LAB‑PRIMARY**, online) |

**Recovery options Veeam lists for the primary restore point** (`50000000‑0000‑4000‑8000‑000000000003`)

| Allowed operation | What it does |
|-------------------|--------------|
| `StartEntireVmRestore` | Launch a full‑VM restore (from the selected restore point) to the original or another host. |
| `StartFCDInstantRecovery` | Instant recovery of a **First‑Class Disk** (FCD) – brings the disk online directly from the backup storage. |
| `StartViVMInstantRecovery` | Instant recovery of a VMware‑Infrastructure VM – boots the VM straight from the backup while the original remains powered off. |
| `StartFlrRestore` | **File‑Level Recovery** – lets you browse the backup and restore individual files/folders. |

> **Note** – The most recent copy‑job restore point (`50000000‑0000‑4000‑8000‑000000000004`) also shows the same set of allowed operations, but the off‑site repository is reported as **offline**, so those recovery actions would only be possible after the repository is brought back online.

**Summary**

* The *latest completed* backup run was the off‑site full copy at 02:12 on 25 Dec 2026 – it succeeded and produced a restore point in the off‑site repository.  
* The *last successful primary* backup ran 5 minutes earlier (02:01 – 02:07 on 25 Dec 2026) and is stored in the primary repository, which is online.  
* For that primary restore point Veeam lists four recovery options: full‑VM restore, FCD instant recovery, VMware instant recovery, and file‑level restore.