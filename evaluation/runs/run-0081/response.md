I'll start by pulling the known workloads and the repository snapshot.


Three VMs known, two repositories (LAB-PRIMARY online, LAB-OFFSITE offline). Now the restore points for each VM.


## Answer

**All three known VMs miss a 24-hour RPO** as of **2026-12-26 03:00:00 +01:00**. Their newest restore point on an online repository is already older than 24 hours, and `vm-batch` has no restore point at all. No VM meets the 24-hour RPO.

### VMs with a point, but older than 24 h (oldest first)

| Rank | VM | Newest point on online repo | Age at 2026-12-26 03:00 +01:00 | Point / job | Repo |
|---|---|---|---|---|---|
| 1 | `vm-db` | 2026-12-25 02:06:18.865 +01:00 (Increment) | **24 h 53 m 41 s** | Production VM Backup (primary, job `…0001`) | LAB-PRIMARY (online) |
| 2 | `vm-web` | 2026-12-25 02:09:40.794 +01:00 (Full) | **24 h 50 m 19 s** | Production VM Backup (primary, job `…0001`) | LAB-PRIMARY (online) |

Both are over the line by less than an hour, so the ranking hinges on a few minutes: `vm-db` is the older of the two.

### VMs with no point on an online repository

| VM | Finding |
|---|---|
| `vm-batch` | Restore-point listing is empty — **no restore point on any repository**, online or offline. It is in the include list of `Production VM Backup` (job `30000000-…-000001`, targets LAB-PRIMARY), enabled, daily 02:00, 14-day retention. The VM has no recorded backup attempts (no latest attempt, no successful primary or copy) and its backup history is empty, so there is nothing to age against the RPO. |

### What was counted

- **Reference time:** 2026-12-26 03:00:00 +01:00. **Eligible points:** restore points whose repository was reported **online** in the repository snapshot — that is LAB-PRIMARY only. `LAB-OFFSITE` (S3Compatible, 98.44 % used, 8 GB free) is reported **offline** in the current snapshot.
- **Copy points excluded by the online rule:** `vm-db`'s newest point overall is 2026-12-25 02:19:12.164 +01:00, a Full from the **BackupCopy** job `Offsite Database Copy` (`…0002`), but it sits on LAB-OFFSITE, which is offline, so it does not satisfy the 24-hour RPO. (The copy point is also newer than the primary point it came from, and the copy job's last run was Success at 2026-12-25 02:12:06 +01:00.)
- **In-progress work not counted:** job `Production VM Backup` shows `status: Running`, `progress_percent: 15`, last session `70000000-…-000006`; `vm-db` has an attempt in state `Working` since 2026-12-25 18:36:03 +01:00 with no restore point yet. An unfinished attempt is not a restore point and does not close the gap.
- **Failed attempts with no point:** `vm-db`'s last completed attempt, 2026-12-25 06:01:04 → 06:04:06 +01:00, ended `Failed` with message **"Could not create VM snapshot"** and no restore point. Job-level `last_result: Failed` on that same session reflects this, and job `…000001` still shows the 2026-12-26 02:00 +01:00 run as `next_run` with no new attempt recorded yet.
- **Gaps visible in the point history:** `vm-db`'s online sequence is 2026-12-22 02:08:24 (Full), 2026-12-23 02:07:12, then 2026-12-25 02:06:18 — nothing from 2026-12-24, consistent with the Failed attempt. `vm-web` has only one point recorded in total (the 2026-12-25 02:09:40 Full).

### Caveats

- Repository online state is taken from the current tool snapshot, not a state reconstructed at 2026-12-26 03:00 +01:00; if LAB-OFFSITE was online then, `vm-db` would have had a much fresher point and would not be in breach.
- The workload search returned only these three VMs (`vm-db`, `vm-web`, `vm-batch`) on the connected server. This is what the search returned, not proof that no other workloads exist elsewhere.
- Restore-point listings report advertised `allowed_operations`, which do not by themselves prove a restore would succeed.