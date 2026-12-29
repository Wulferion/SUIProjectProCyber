I’ll check `vm-db`’s backup history and recorded restore points, separating primary backups from copies and completed attempts from any still running.
The **latest completed backup attempt failed**. Veeam reported **“Could not create VM snapshot”**; this message does not establish the underlying cause.

- **Job:** `Production VM Backup` — primary backup
- **Started:** December 25, 2026 at 06:01:04 **(UTC+01:00)**
- **Ended:** December 25, 2026 at 06:04:06 **(UTC+01:00)**
- **Result:** Failed; **0 bytes transferred** and no restore point recorded
- A newer primary attempt started at **18:36:03 (UTC+01:00)** and was still **Working**, with no result or end time, so it is not counted as completed.

### Last successful primary backup

`Production VM Backup` succeeded on **December 25, 2026**, running from **02:01:04 to 02:07:09 (UTC+01:00)** and transferring **2 GiB**. It recorded an **incremental restore point** created at **02:06:18 (UTC+01:00)** in **`LAB-PRIMARY`**, which is currently reported **online**.

A later **backup copy** also succeeded, but that was not a primary backup: `Offsite Database Copy` completed at **02:20:17 (UTC+01:00)** and recorded a full restore point at **02:19:12** in **`LAB-OFFSITE`**, currently reported **offline**.

### Advertised recovery options

Veeam lists these operations for **all four recorded restore points**:

| API operation | Recovery option |
|---|---|
| `StartEntireVmRestore` | Entire VM restore |
| `StartFCDInstantRecovery` | FCD instant recovery |
| `StartViVMInstantRecovery` | VMware VM instant recovery |
| `StartFlrRestore` | File-level restore |

The available points are the three primary points from **December 22, 23, and 25**, plus the **December 25 offsite copy** point. These are advertised operations, not proof that recovery will succeed; repository availability and actual recoverability still need to be considered.