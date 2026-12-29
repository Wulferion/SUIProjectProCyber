### Latest completed backup attempt

The latest **completed** attempt for `vm-db` **failed**:

- **Job:** `Production VM Backup` — primary backup
- **Started:** 2026-12-25 06:01:04 **+01:00**
- **Ended:** 2026-12-25 06:04:06 **+01:00**
- **Result:** `Failed` / `Stopped`
- **Veeam message:** “Could not create VM snapshot”
- **Data transferred:** 0 bytes
- **Restore point:** None recorded for this attempt

A newer primary-backup attempt is still **in progress** (`Working`), started at 2026-12-25 18:36:03 **+01:00**, with no result or restore point recorded yet.

### Last successful primary backup

- **Job:** `Production VM Backup`
- **Started:** 2026-12-25 02:01:04 **+01:00**
- **Completed:** 2026-12-25 02:07:09 **+01:00**
- **Data transferred:** 2,147,483,648 bytes (2 GiB)
- **Restore point:** `50000000-0000-4000-8000-000000000003`
- **Point created:** 2026-12-25 02:06:18 **+01:00**
- **Type / malware status:** Increment / Clean
- **Repository:** `LAB-PRIMARY` — reported online

A later **backup copy**, not a primary backup, also succeeded and created a Full point at 02:19:12 **+01:00** in `LAB-OFFSITE`; that repository is currently reported **offline**.

### Recovery options listed by Veeam

All four recorded restore points list the same operations:

| Veeam operation | Recovery option |
|---|---|
| `StartEntireVmRestore` | Entire VM restore |
| `StartFCDInstantRecovery` | FCD instant recovery |
| `StartViVMInstantRecovery` | VMware VM instant recovery |
| `StartFlrRestore` | File-level restore |

Recorded points are the primary Increment from **2026-12-25**, primary Increment from **2026-12-23**, primary Full from **2026-12-22**, and the offsite-copy Full from **2026-12-25**. These advertised operations and repository states do **not** by themselves prove that a restore will succeed.