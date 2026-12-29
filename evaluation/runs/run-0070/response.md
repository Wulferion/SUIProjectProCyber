**Latest completed backup attempt ( 2026‑12‑25 )**  
| Time (CET) | Job | Type | Result | Message |
|------------|-----|------|--------|---------|
| 06:01 – 06:04 | **Production VM Backup** (job `30000000‑…‑0001`) | Primary | **Failed** | *Could not create VM snapshot* |

The attempt that is still running (started 18:36 on 2026‑12‑25) has not finished yet, so the **latest *completed*** attempt is the failure shown above.

---

### Last successful **primary** backup  

| Backup start | End | Job | Restore‑point ID | Backup kind |
|--------------|-----|-----|------------------|-------------|
| 2026‑12‑25 02:01 04 +01:00 | 2026‑12‑25 02:07 09 +01:00 | **Production VM Backup** (job `30000000‑…‑0001`) | `50000000‑…‑0003` | Primary (Incremental) |

(Previous successful primaries were on 2026‑12‑23 and 2026‑12‑22.)

---

### Recovery options Veeam lists for that restore point  

For the most recent primary restore point (`50000000‑…‑0003`) the **allowed_operations** are:

| Operation | What it does |
|-----------|--------------|
| **StartEntireVmRestore** | Full VM restore to the original or alternate location |
| **StartFCDInstantRecovery** | Instant recovery of a specific virtual disk (File‑Level Recovery) |
| **StartViVMInstantRecovery** | Instant VM recovery (boot the VM directly from the backup) |
| **StartFlrRestore** | File‑Level Recovery – browse and restore individual files/folders |

The repository that holds this point (`LAB‑PRIMARY`) is currently **online**, so those operations are available.

---

**Summary**

* The most recent *completed* backup for `vm‑db` failed because Veeam could not create a VM snapshot.  
* The last *successful* primary backup completed on **2026‑12‑25 at 02:01 CET** (incremental).  
* Veeam reports four recovery actions for that backup: full VM restore, instant VM restore, instant disk recovery, and file‑level restore.