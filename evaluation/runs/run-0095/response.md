I'll start by finding the workload and understanding what backup objects exist for it.


Found it. Now let me look at its configured jobs, backup state, and restore points.


Both jobs reference distinct repositories. Let me verify the repositories' actual state, since the offsite point reported `repository_online: false`.


Let me establish a reference time so the state observations are anchored.


## Answer

**Yes in configuration — but the redundancy is much thinner than the policy implies, and both sides have current problems.**

`vm-db` IS covered by two distinct jobs writing to two distinct repositories:

| Role | Job | Job type | Repository | Retention policy |
|---|---|---|---|---|
| **Primary** | Production VM Backup (`30000000-…-0001`) | Backup | LAB-PRIMARY (WinLocal) | 14 days (GFS off) |
| **Secondary copy** | Offsite Database Copy (`30000000-…-0002`) | BackupCopy | LAB-OFFSITE (S3-compatible) | 7 restore points (GFS off) |

The copy job's source is the **Production VM Backup job**, and it explicitly excludes `vm-web` and `vm-batch`, so `vm-db` is copied from the primary job's backup chain rather than re-read from vCenter.

### What actually exists right now (reference time 2026-12-28 18:07 +01:00)

**LAB-PRIMARY — online, 35.18% used (720.5 / 2048 GB):** 3 restore points, all `Clean`, all advertised as restore-capable:

| Point | Created | Type |
|---|---|---|
| `50000000-…-0001` | 2026-12-22 02:08:24 +01:00 | Full |
| `50000000-…-0002` | 2026-12-23 02:07:12 +01:00 | Increment |
| `50000000-…-0003` | 2026-12-25 02:06:18 +01:00 | Increment |

**LAB-OFFSITE — offline, 98.44% used (504 / 512 GB, 8 GB free):** exactly **1** restore point:

| Point | Created | Type |
|---|---|---|
| `50000000-…-0004` | 2026-12-25 02:19:12 +01:00 | Full |

### Caveats worth checking before you rely on this

1. **Only one copy exists, against a 7-restore-point retention.** The copy job has produced a single successful point (`80000000-…-0005`, 2026-12-25 02:12:26–02:20:17 +01:00). Redundancy is currently one offsite full — not a rolling set.
2. **The offsite repository is offline and essentially full.** LAB-OFFSITE reports `online: false` with 8 GB free. The restore point on it still lists restore operations as allowed, but an offline repository and an advertised operation do not show that a restore would succeed. My earlier verification on the point itself also reported `repository_online: false`.
3. **The primary job's last completed attempt failed.** Attempt `80000000-…-0006`, 2026-12-25 06:01:04–06:04:06 +01:00, `Stopped / Failed`, message: **"Could not create VM snapshot"**, 0 bytes transferred, no restore point. That is Veeam's reported message; it does not by itself establish the cause.
4. **An attempt is listed as still running and looks stale.** The newest record is `80000000-…-0007`, `state: Working`, started 2026-12-25 18:36:03 +01:00, with no end time, no result, and no restore point. Relative to the 2026-12-28 18:07 +01:00 reference time that is over three days old, and the job's reported next run (2026-12-26 02:00 +01:00) has also passed. The job-level state shows `Running` at 15% with `last_result: Failed`. I can't tell from these tools whether that session is genuinely still executing or is a stale record — it's worth checking in the Veeam console.
5. **Nothing successful is newer than 2026-12-25.** The newest primary point (incremental, 12-25 02:06) and the only copy point (12-25 02:19) are both ~3.5 days old at the reference time. The returned history (6 attempts spanning 12-22 to 12-25) contains no attempts on 12-24 and no copy attempts other than the single successful one.

**Bottom line:** the architecture provides for primary + offsite copy, but functional redundancy rests on a single offsite full on an offline, 98%-full repository, while the primary job's most recent completed run failed with a snapshot error.