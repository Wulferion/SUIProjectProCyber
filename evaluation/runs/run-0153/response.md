I'll start by gathering the landscape: workloads, repositories, and jobs.


Now the restore points for each known VM.


## Answer

At the stated reference time **2026-12-26 02:08 +01:00** (cutoff = **2026-12-25 02:08 +01:00**), exactly **one** of the three known VMs has a newest restore point on an online repository that is more than 24 hours old: **vm-db**.

### VMs whose newest online-repository point is >24h old

| VM | Newest point on an online repo | Type / Job | Repository (online) | Age at reference |
|---|---|---|---|---|
| vm-db | 2026-12-25 02:06:18.865 +01:00 | Increment · "Production VM Backup" (Backup) | LAB-PRIMARY (`online: true`) | **24 h 01 m 41 s** |

### VMs checked but not qualifying

| VM | Newest point on an online repo | Repository | Age at reference | Why it doesn't qualify |
|---|---|---|---|---|
| vm-web | 2026-12-25 02:09:40.794 +01:00 (Full) | LAB-PRIMARY (`online: true`) | 23 h 58 m 19 s | Under the 24-hour threshold by ~1 m 41 s |

### VMs with no restore points

| VM | Finding |
|---|---|
| vm-batch | No restore points recorded. `get_workload_restore_points` returned an empty result, and workload backup history returned an empty result — so there is no attempt to point to either. It *is* a member of the configured job "Production VM Backup" (enabled), with no recorded attempts for this VM. |

### Details worth checking

- **vm-db's newest point overall is not on an online repository.** The most recent point for vm-db is `50000000-…-0004`, created **2026-12-25 02:19:12.164 +01:00** by the "Offsite Database Copy" job (type `BackupCopy`, a *copy*, not the primary) on **LAB-OFFSITE**, whose `repository_online: false`. It is only ~11 minutes old at the reference time, but it sits on an offline repository, so it does not satisfy "on an online repository." The 24h-old point above is the primary incremental in LAB-PRIMARY.
- **Why vm-db has nothing newer on LAB-PRIMARY:** its last completed attempt (2026-12-25 06:01:04 → 06:04:06 +01:00) was `Stopped / Failed` with the message Veeam reported: **"Could not create VM snapshot"**, no restore point produced. An attempt is still shown as `Working` (started 2026-12-25 18:36:03 +01:00, 0 bytes transferred, no end time), and the job "Production VM Backup" shows status `Running`, `last_result: Failed`, next run `2026-12-26 02:00:00 +01:00`. So its last successful primary backup remains the 2026-12-25 02:06 point.
- **Repository state caveat:** LAB-OFFSITE is offline and 98.44% utilized (8 GB free of 512 GB); LAB-PRIMARY is online at 35.18% used. `allowed_operations` listed on the points (including instant recovery and FLR) are advertised capabilities only — they do not demonstrate that a restore would succeed.

**Counting notes:** I counted the newest restore point per VM across all repositories regardless of type, then filtered to points whose `repository_online` is `true` in this snapshot, then compared that timestamp to the 2026-12-25 02:08 +01:00 cutoff. All timestamps are as reported by Veeam with `+01:00` offsets. "Known VMs" means the three objects returned by the workload search (vm-db, vm-web, vm-batch); an empty search result on this server is not proof that other VMs do not exist elsewhere. Note that the tool-reported current clock (2026-12-28) is later than the reference time you specified; I anchored all age calculations to your stated snapshot time.