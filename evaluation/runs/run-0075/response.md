I'll look up the details for `vm-db` — its backup history, restore points, and policy.
Here's the picture for **vm-db** (all times UTC+01:00, as reported by Veeam):

## Latest completed backup attempt — **Failed**
The most recent attempt that has finished is the **primary** backup from job **"Production VM Backup"**:

| Field | Value |
|---|---|
| Started | 2026-12-25 06:01:04 |
| Ended | 2026-12-25 06:04:06 |
| Result | **Failed** — Veeam message: *"Could not create VM snapshot"* |
| Data transferred | 0 bytes |

Note: a newer primary attempt (same job) is currently **in progress** ("Working", started 2026-12-25 18:36:03, no result yet), so the 06:01 failure is the latest *completed* attempt. The failure message is what Veeam reported; it doesn't establish the underlying cause.

## Last successful primary backup
- **Job:** "Production VM Backup" (primary backup to repository **LAB-PRIMARY**)
- **Ran:** 2026-12-25 02:01:04 → 02:07:09, result **Success**
- **Restore point created:** 2026-12-25 02:06:18, type **Increment**, malware status **Clean**, ~2 GiB transferred

(There was also a successful **copy** to the "Offsite Database Copy" job at 02:12:26 the same morning — that's a copy, not a primary backup.)

## Recovery options Veeam lists
All four recorded restore points advertise the same four operations:
- **StartEntireVmRestore** — full VM restore
- **StartFCDInstantRecovery** — instant recovery
- **StartViVMInstantRecovery** — instant VM recovery
- **StartFlrRestore** — file-level restore

Available restore points, newest first:

| Created | Type | Job / Repository | Repo online? |
|---|---|---|---|
| 2026-12-25 02:19 | Full | Offsite Database Copy / LAB-OFFSITE | **No** |
| 2026-12-25 02:06 | Increment | Production VM Backup / LAB-PRIMARY | Yes |
| 2026-12-23 02:07 | Increment | Production VM Backup / LAB-PRIMARY | Yes |
| 2026-12-22 02:08 | Full | Production VM Backup / LAB-PRIMARY | Yes |

⚠️ One caveat: the offsite restore point's repository (**LAB-OFFSITE**) is currently reported **offline**, so even though the operations are advertised, that point isn't recoverable right now. The three primary restore points on **LAB-PRIMARY** are on an online repository — but as always, listed operations don't guarantee a restore will succeed; a test restore would confirm that.