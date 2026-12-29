**Yes, `vm-batch` is currently covered by a backup policy—but there is no recorded evidence of a recoverable backup.**

### Policy coverage
- **Job:** `Production VM Backup` — enabled, type **Backup**
- **Schedule:** Automatic, daily at **02:00 local time**
- **Retention:** **14 days**; GFS retention is disabled
- **Destination repository:** `LAB-PRIMARY`
- No unresolved job memberships were reported.

### Recovery evidence
- **Recorded restore points:** **None**; the restore-point query returned no points, including offline points.
- **Backup or copy attempts for `vm-batch`:** **None recorded**.
- **Latest successful primary backup or copy:** **None recorded**.

The job is currently **Running at 15%**, but that is **job-level runtime state**, not a completed backup or restore point for `vm-batch`. Its previous job-level result was **Failed**, with the last run reported at **2026-12-25 18:35:10.473201 +01:00** and the next run at **2026-12-26 02:00:00 +01:00**.

**Conclusion:** `vm-batch` is configured for protection, but the connected Veeam server currently provides **no restore point or successful VM-specific backup history to support recoverability**. The running job does not yet change that conclusion.