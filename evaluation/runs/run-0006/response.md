I'll look up `vm-db` and its backup history.


**Last successful primary backup task for `vm-db` finished at 2026-12-25 02:07:09.886 +01:00** (started 02:01:04.184 +01:00, ~6 minutes).

| Field | Value |
|---|---|
| Workload | `vm-db` (VMware, `vcenter.lab.example\LabDC\Production\vm-db`) |
| Job | Production VM Backup (BackupJob, primary) |
| Attempt ID | 80000000-0000-4000-8000-000000000003 |
| Result | Success |
| Start → End | 2026-12-25T02:01:04.184323+01:00 → 2026-12-25T02:07:09.886090+01:00 |
| Restore point created | 50000000-0000-4000-8000-000000000003 |
| Transferred | 2,147,483,648 bytes (2 GiB) |

Two things to be aware of, since that success is not the most recent activity:

- **Latest completed attempt failed.** Attempt 80000000-0000-4000-8000-000000000006 ran 2026-12-25T06:01:04.451002+01:00 → 06:04:06.895182+01:00 (same primary job) with result **Failed**, message: *"Could not create VM snapshot"*. No restore point was created. That message is what Veeam reported; it does not establish the underlying cause.
- **An attempt is in progress now.** Attempt 80000000-0000-4000-8000-000000000007, session "Production VM Backup", started 2026-12-25T18:36:03.513802+01:00, state **Working** (no end time or result yet). The job-level state shows Running at 15% progress, with last result Failed from the 18:35:10 run.

Separately, the most recent successful **copy** (not a primary backup) is from the Offsite Database Copy job: ended 2026-12-25T02:20:17.323710+01:00, restore point 50000000-0000-4000-8000-000000000004. Copies are listed apart from primary backups and are not counted in the answer above.