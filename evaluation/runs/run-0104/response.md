**Yes — `vm-db` has both a primary backup and a secondary copy configured**, but the copy's repository is currently offline, which limits actual redundancy right now. Here's the breakdown:

## Backup jobs

| | Primary | Secondary copy |
|---|---|---|
| **Job** | Production VM Backup | Offsite Database Copy |
| **Type** | Backup | BackupCopy |
| **Enabled** | Yes | Yes |
| **Schedule** | Daily at 02:00 (every day) | Immediate (continuous, triggered after source backup) |
| **Repository** | LAB-PRIMARY (WinLocal) | LAB-OFFSITE (S3-compatible) |
| **Retention** | 14 days | 7 restore points |
| **GFS** | Disabled | Disabled |

## Repository health (important caveat)

| Repository | Online | Capacity | Utilization |
|---|---|---|---|
| LAB-PRIMARY | ✅ Online | 2,048 GB | 35% (1,327.5 GB free) |
| LAB-OFFSITE | ❌ **Offline** | 512 GB | **98.4% (only 8 GB free)** |

## Restore points recorded

- **LAB-PRIMARY (primary):** Full on 2026-12-22 02:08, increments on 2026-12-23 and 2026-12-25 (~02:06 CET each). Repository online.
- **LAB-OFFSITE (copy):** One Full from the 2026-12-25 copy run (02:12–02:20 CET, ~20 GB transferred), but the repository is reported **offline**, so this copy is not currently available for restore.

## Additional observations

- The most recent **primary** attempt (2026-12-25 06:01–06:04 CET) **failed** with "Could not create VM snapshot" — no restore point was produced.
- A new primary run is **currently in progress** (started 2026-12-25 18:36 CET, ~15% progress).
- The LAB-OFFSITE repository being ~98% full will likely block the next copy even once it comes back online.

**Bottom line:** redundancy is configured (14-day primary on LAB-PRIMARY + 7-point offsite copy on LAB-OFFSITE), but effective redundancy is degraded until LAB-OFFSITE is brought back online and its capacity freed up. The advertised restore operations on the offsite point don't prove recoverability while the repository is offline.