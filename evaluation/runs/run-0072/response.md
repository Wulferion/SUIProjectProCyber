**Latest completed backup attempt (primary)**  
| Attempt ID | Job | Start time (UTC+1) | End time (UTC+1) | Result | Message |
|------------|-----|--------------------|------------------|--------|---------|
| 80000000‑0000‑4000‑8000‑000000000006 | Production VM Backup (job 30000000‑0000‑4000‑8000‑000000000001) | 2026‑12‑25 06:01:04.451 | 2026‑12‑25 06:04:06.895 | **Failed** | *Could not create VM snapshot* |

The most recent attempt (`id …006`) finished with a **failure** because Veeam could not create a VM‑snapshot of `vm‑db`.

---

**Last successful primary backup**  

The newest primary backup that completed successfully is:

| Restore‑point ID | Backup kind | Start time (UTC+1) | End time (UTC+1) | Type | Job |
|------------------|-------------|--------------------|------------------|------|-----|
| 50000000‑0000‑4000‑8000‑000000000003 | Primary | 2026‑12‑25 02:01:04.184 | 2026‑12‑25 02:07:09.886 | Incremental | Production VM Backup (job 30000000‑0000‑4000‑8000‑000000000001) |

So the **last successful primary backup** occurred on **25 Dec 2026 at 02:01 CET**, finishing at 02:07 CET.

---

**Recovery options reported for that restore point**  

The restore point (`id 50000000‑…‑0003`) lists the following allowed operations:

| Operation | Meaning |
|-----------|---------|
| **StartEntireVmRestore** | Full VM restore (restore the VM to a target host or the original location). |
| **StartFCDInstantRecovery** | Instant Recovery of a *First Class Disk* (mount the disk as a VM without full restore). |
| **StartViVMInstantRecovery** | Instant Recovery of a *VMware‑Integrated* VM (boot the VM directly from the backup). |
| **StartFlrRestore** | File‑level restore (recover individual files/folders from the backup). |

These are the recovery options Veeam makes available for the most recent successful primary backup of `vm‑db`.