## Answer

**Both VMs that have any restore point miss the 24-hour RPO as of 2026-12-26 03:00 +01:00.** Only `LAB-PRIMARY` was online in the snapshot, so points on `LAB-OFFSITE` (online: false, 98.44% used, 8 GB free) were not counted.

### VMs missing 24h RPO — ranked by age of newest point on an online repository (oldest first)

| # | VM | Newest point on an online repo | Type / job | Repository | Age at 2026-12-26 03:00 +01:00 |
|---|---|---|---|---|---|
| 1 | `vm-db` | 2026-12-25 02:06:18.865 +01:00 | Increment — *Production VM Backup* (primary) | LAB-PRIMARY (online) | **24 h 53 m 42 s** |
| 2 | `vm-web` | 2026-12-25 02:09:40.794 +01:00 | Full — *Production VM Backup* (primary) | LAB-PRIMARY (online) | **24 h 50 m 20 s** |

Both exceed 24 h, so neither has a recovery point within the window.

### VMs with no point on an online repository

| VM | Situation |
|---|---|
| `vm-batch` | No restore points recorded at all (`get_workload_restore_points` returned an empty list). It is listed in *Production VM Backup* (job `30000000-…-0001`), but no backup attempt exists for it — no latest attempt, no completed attempt, no successful primary backup or copy. |

### Points excluded from the ranking

- `vm-db` copy point `50000000-…-0004`, created 2026-12-25 02:19:12.164 +01:00 by *Offsite Database Copy* on **LAB-OFFSITE** — not counted because that repository is reported `online: false` in the snapshot. It is newer than the counted primary point, but an offline repository does not qualify.
- An advertised restore operation on a point (all points list `StartEntireVmRestore` etc.) and the online state of LAB-PRIMARY do not by themselves show a restore would succeed.

### Relevant runtime context at the reference time

- *Production VM Backup* — job status `Running`, `last_result: Failed`, last run 2026-12-25 18:35:10.473 +01:00, next run 2026-12-26 02:00:00 +01:00 (i.e. after the reference time), progress 15%. Job-level state can reflect other VMs in the job.
- `vm-db` task attempt `80000000-…-0007` is **in progress** (`Working`, no result) since 2026-12-25 18:36:03.513 +01:00, 0 bytes transferred, **no restore point created** — so it does not close the RPO gap.
- `vm-db`'s last completed primary attempt `80000000-…-0006` **Failed** at 06:01–06:04 on 2026-12-25 with the Veeam-reported message “Could not create VM snapshot” (no restore point). The older successful increments from 2026-12-23 02:07 and the full from 2026-12-22 02:08 are far outside 24 h.
- `vm-web`'s last attempt (2026-12-25 02:02:03–02:10:09 +01:00) succeeded and produced the point counted above; there is no later attempt for it.
- *Offsite Database Copy* is `Stopped` with `last_result: Success` (last run 2026-12-25 02:12:06 +01:00) and no next run; it covers `vm-db` only.

**Caveats:** the search returned three workloads on the connected server; an empty result for a name is not proof of absence elsewhere on other servers. Repository online states, job states and restore points are as the tools reported them; no root cause is asserted for the failed snapshot attempt or for LAB-OFFSITE being offline.