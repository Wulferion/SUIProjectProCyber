I'll look up `vm-db` on the connected server.


**Last successful primary backup task: it finished at 2026-12-25 02:07:09 +01:00.**

| Field | Value |
|---|---|
| Workload | `vm-db` (VMware, `vcenter.lab.example\LabDC\Production\vm-db`) |
| Job | Production VM Backup (`BackupJob`, primary) |
| Task started | 2026-12-25 02:01:04 +01:00 |
| Task finished | 2026-12-25 02:07:09 +01:00 |
| Result | Success |
| Restore point created | `50000000-0000-4000-8000-000000000003` |
| Data transferred | 2,147,483,648 bytes (2 GiB) |

Why this one and not later activity:

- **18:36:03 +01:00 (today)** — Production VM Backup task is still **Working** (`end_time` null, no restore point, 0 bytes transferred). It is an in-progress attempt, not a completed success.
- **06:01:04 → 06:04:06 +01:00 (today)** — Production VM Backup task **Failed**; Veeam reported the message *"Could not create VM snapshot"*. No restore point was created.
- **02:12:26 → 02:20:17 +01:00 (today)** — Offsite Database Copy succeeded, but that is a **copy** job (`backup_kind: copy`), not a primary backup, so it is excluded from this answer.

Earlier successful primary backups for context: 2026-12-23 02:01–02:08 +01:00 and 2026-12-22 02:01–02:09 +01:00, both in the same Production VM Backup job.

One caveat on scope: this covers the task attempts recorded for `vm-db` in the connected server's history. Success here reflects Veeam's recorded task result and restore-point creation; it does not by itself confirm the restore point is recoverable.