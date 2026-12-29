I'll look up the workload first, then check its policy coverage and restore points.


Found it. Now checking policy coverage and restore points.


Policy coverage is confirmed, but the restore-point list came back empty. Let me check the attempt history and the target repository before concluding.


Let me anchor the timing so I can place the job state relative to now.


## Answer

**Yes — `vm-batch` is covered by an enabled backup policy, but there is no evidence it can currently be recovered.** The tooling returned zero restore points and zero attempt records for this workload, so recoverability is unproven.

Reference time for all comparisons: **2026-12-28 20:15:44 +01:00** (Europe/Prague).

### Policy coverage — confirmed

`vm-batch` (VMware, `vcenter.lab.example\LabDC\Production\vm-batch`, id `10000000-0000-4000-8000-000000000003`) is a confirmed member of one job:

| Field | Value |
|---|---|
| Job | `Production VM Backup` (type Backup, id `30000000-...-000000000001`) |
| Enabled / automatic | Yes — `runAutomatically: true` |
| Schedule | Daily, 02:00 local, all seven days |
| Retention | 14 days (GFS weekly/monthly/yearly all disabled) |
| Repository | `LAB-PRIMARY` (`40000000-...-000000000001`) |

`unknown_membership_jobs` was empty, so there are no unresolved job selections to caveat this. This is **current configuration only** — it shows intent to back up, not that a backup happened.

### Recovery evidence — none found

| Source | Result |
|---|---|
| Restore points | **Empty** — no recorded restore points (offline points would also appear here) |
| Backup/copy attempt history | **Empty** — no attempts on record for this VM |
| `latest_attempt` | `null` |
| `latest_completed_attempt` | `null` |
| `latest_successful_primary_backup` | `null` |
| `latest_successful_copy` | `null` |

Both the restore-point and history searches returned **successfully, with no matches**. That means no matching backup object was found on the connected server — it is not proof the VM has never been protected everywhere. But as it stands, there is no restore point to restore from and no completed attempt to point at, so I can't offer any evidence of recoverability.

Note that even had points been listed, advertised restore operations and an online repository would not by themselves prove a restore succeeds.

### Additional observations

**Job-level state looks stale.** The job reports `status: Running` at `progress_percent: 15`, but its own timestamps are inconsistent with the reference time:

- `last_run`: 2026-12-25 18:35:10 +01:00 (about 3 days before the reference time)
- `last_result`: **Failed**
- `next_run`: 2026-12-26 02:00:00 +01:00 (about 2 days in the past)

So a "Running" indication sits alongside a failed last result and a next-run time that has already passed. I'm reporting this as a discrepancy in the reported state, not diagnosing a cause. Also bear in mind this is job-level runtime state, which can reflect other VMs in the same job — it is not a statement about `vm-batch` specifically. With no per-VM attempts recorded, the workload's own task outcome is unknown.

**Copy path is unavailable.** The only other repository, `LAB-OFFSITE` (S3Compatible), is **offline** and **98.44% full** (504 of 512 GB used). `LAB-PRIMARY` is online at 35.18% utilization (720.5 of 2048 GB used), so the configured primary target itself has capacity and is reachable. There are no copies of this VM regardless.

### Suggested next step

The configured job is intended to protect this VM, but nothing recorded backs that up. Worth checking the `Production VM Backup` job session `70000000-0000-4000-8000-000000000006` to see why the last run failed and whether it has produced anything for other members of the job. If you'd like, I can pull that job's details and full attempt history — just confirm, since that widens the scope beyond `vm-batch`.