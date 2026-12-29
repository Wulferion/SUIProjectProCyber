**`vm-db` has 4 recorded restore points.** All timestamps are UTC+01:00.

| # | Created | Type | Source job | Job type | Repository | Repo online |
|---|---------|------|-----------|----------|------------|-------------|
| 1 | **2026-12-25 02:19:12** | Full | Offsite Database Copy | BackupCopy | LAB-OFFSITE | ❌ No |
| 2 | 2026-12-25 02:06:18 | Increment | Production VM Backup | Backup | LAB-PRIMARY | ✅ Yes |
| 3 | 2026-12-23 02:07:12 | Increment | Production VM Backup | Backup | LAB-PRIMARY | ✅ Yes |
| 4 | **2026-12-22 02:08:24** | Full | Production VM Backup | Backup | LAB-PRIMARY | ✅ Yes |

**Oldest point:** `2026-12-22 02:08:24 +01:00` — Full backup from *Production VM Backup* on LAB-PRIMARY (online).

**Newest point (overall):** `2026-12-25 02:19:12 +01:00` — Full backup from the *Offsite Database Copy* job on **LAB-OFFSITE, which is currently offline** (repository_online: false).

**Newest point on an online repository:** `2026-12-25 02:06:18 +01:00` — Increment backup from *Production VM Backup* on **LAB-PRIMARY (online)**. This is the most recent point you can rely on from an available repository.

A couple of caveats worth flagging:
- These are recorded restore points and their advertised operations only; an online repository and a listed restore operation do not guarantee a restore will actually succeed.
- Note the newest overall point sits on an offline repository (LAB-OFFSITE), so if you need the latest *recoverable* point right now, that's the LAB-PRIMARY increment from 2026-12-25 02:06:18, not the offsite full.