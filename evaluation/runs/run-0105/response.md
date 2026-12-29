I'll look up `vm-db`'s configuration and backup data.
**Yes — `vm-db` has a primary backup plus a secondary offsite copy.** Two confirmed jobs back it, both enabled.

## The two jobs

| | Primary | Secondary copy |
|---|---|---|
| Job name | Production VM Backup | Offsite Database Copy |
| Type | Backup | BackupCopy |
| Repository | LAB-PRIMARY | LAB-OFFSITE |
| Repository type | WinLocal (2 TB) | S3Compatible (512 GB) |
| Repository online | ✅ online (35.2% used, 1,327 GB free) | ❌ **offline** (98.4% used, 8 GB free) |
| Schedule | Daily, 02:00 local, every day | Immediate / continuous after the source backup |
| Retention | 14 days | 7 restore points |
| GFS | Disabled | Disabled |
| Job state | Running now, 15% | Stopped, last result Success |

## Latest results per workload

- **Primary** — last completed attempt **failed** on 2026-12-25 at 06:04 (+01:00) with the message "Could not create VM snapshot". A new attempt started at 18:36 (+01:00) and is still in progress.
- **Primary, last success** — 2026-12-25 02:01 → 02:07 (+01:00), restore point created 02:06, increment, 2 GiB transferred, malware status Clean.
- **Copy, last success** — 2026-12-25 02:12 → 02:20 (+01:00), restore point created 02:19, full, 20 GiB transferred, Clean.
- Next primary run scheduled 2026-12-26 02:00 (+01:00).

## Restore points recorded

| Created (+01:00) | Type | Job | Repository | Repo online |
|---|---|---|---|---|
| 2026-12-25 02:19 | Full | Offsite Database Copy | LAB-OFFSITE | ❌ no |
| 2026-12-25 02:06 | Increment | Production VM Backup | LAB-PRIMARY | ✅ |
| 2026-12-23 02:07 | Increment | Production VM Backup | LAB-PRIMARY | ✅ |
| 2026-12-22 02:08 | Full | Production VM Backup | LAB-PRIMARY | ✅ |

## What this means for redundancy

The redundancy is **configured**, but it is not currently usable at the offsite location:

- LAB-OFFSITE is reported **offline**, so the copy's restore point — and all prior copies held there — are not reachable from this server right now. Being offline does not mean the data is gone, but nothing recoverable can be confirmed at this moment. The advertised restore operations on the copy's restore point don't prove a restore would succeed.
- The copy repository is at **98.4% capacity (8 GB free)** with 7-restore-point retention, so capacity should be checked before the next copy run.
- Retention is asymmetric: 14 days on primary vs. 7 restore points offsite. The two do not give you a 14-day offsite window.
- The primary's current failure ("Could not create VM snapshot") is what Veeam reported; no root cause is established here. If the in-progress attempt also fails, the newest usable restore point is the 2026-12-25 02:06 increment on LAB-PRIMARY.