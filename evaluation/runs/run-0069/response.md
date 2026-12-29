The **latest completed backup attempt for `vm-db` failed** because Veeam reported **“Could not create VM snapshot.”** A newer primary backup attempt is currently still **Working**, so it is not included as a completed attempt.

### Latest completed attempt

| Detail | Result |
|---|---|
| Job | **Production VM Backup** — primary backup |
| Started | **2026-12-25 06:01:04 +01:00** |
| Ended | **2026-12-25 06:04:06 +01:00** |
| State / result | **Stopped / Failed** |
| Veeam message | **Could not create VM snapshot** |
| Data transferred | **0 bytes** |
| Restore point created | **None** |

The subsequent **Production VM Backup** attempt started at **2026-12-25 18:36:03 +01:00** and was still **Working**, with no result or restore point recorded.

### Last successful primary backup

**Production VM Backup** succeeded on **2026-12-25**, starting at **02:01:04 +01:00** and finishing at **02:07:09 +01:00**. It transferred **2 GiB** and produced:

- **Incremental restore point:** `50000000-0000-4000-8000-000000000003`
- **Restore-point creation time:** **2026-12-25 02:06:18 +01:00**
- **Malware status:** **Clean**
- **Repository:** **LAB-PRIMARY**, currently reported **online**

There was also a later successful **Offsite Database Copy**—a backup copy, not a primary backup—which created a **Full** restore point at **2026-12-25 02:19:12 +01:00** on **LAB-OFFSITE**. That repository is currently reported **offline**.

### Recovery options Veeam lists

Veeam lists the same four allowed operations for every recorded `vm-db` restore point:

- **Entire VM restore** — `StartEntireVmRestore`
- **FCD instant recovery** — `StartFCDInstantRecovery`
- **VMware VM instant recovery** — `StartViVMInstantRecovery`
- **File-level restore** — `StartFlrRestore`

| Restore-point creation time (+01:00) | Type | Source job | Repository status |
|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Offsite Database Copy | **LAB-OFFSITE — offline** |
| 2026-12-25 02:06:18 | Increment | Production VM Backup | **LAB-PRIMARY — online** |
| 2026-12-23 02:07:12 | Increment | Production VM Backup | **LAB-PRIMARY — online** |
| 2026-12-22 02:08:24 | Full | Production VM Backup | **LAB-PRIMARY — online** |

These are **advertised recovery operations**, not proof that a restore will succeed; repository availability and actual recoverability still need to be validated.