I'll look up the backup history for `vm-db`.


**Last successful primary backup task for `vm-db`: finished 2026-12-25 at 02:07:09 +01:00** (started 2026-12-25 02:01:04 +01:00, runtime ≈ 6 min).

| Field | Value |
|---|---|
| Workload | `vm-db` (VMware, `vcenter.lab.example\LabDC\Production`) |
| Task / session | `Production VM Backup` (BackupJob, `backup_kind: primary`) |
| Job ID | `30000000-0000-4000-8000-000000000001` |
| Session ID | `70000000-0000-4000-8000-000000000004` |
| Attempt ID | `80000000-0000-4000-8000-000000000003` |
| Start (local) | 2026-12-25 02:01:04.18 +01:00 |
| **End (local)** | **2026-12-25 02:07:09.89 +01:00** |
| Result | Success |
| Restore point created | `50000000-0000-4000-8000-000000000003` |
| Transferred | 2,147,483,648 bytes (2 GiB) |

Reference time for context: now is 2026-12-28 17:10 +01:00 (16:10 UTC), so that success is roughly **3 days 15 hours** old.

Two things to be aware of, since "last successful" is not the same as "most recent":

- **A primary attempt started after it is still open.** The same job shows an attempt in state `Working` with no end time and no result, started 2026-12-25 18:36:03 +01:00 (attempt `...0007`) — i.e. it has been reporting as in progress for over 3 days. A `Working` attempt with no end time is not a completed success, so I did not count it.
- **The attempt between them failed.** At 2026-12-25 06:01:04 +01:00 → 06:04:06 +01:00 the same `Production VM Backup` job ran and stopped with result `Failed`, Veeam's message: "Could not create VM snapshot". No restore point was created. I'm reporting that message as Veeam recorded it; I can't tell the underlying cause from this data.

Also present but excluded from the answer: a successful **copy** task `Offsite Database Copy` (`backup_kind: copy`, job `...0002`) ended 2026-12-25 02:20:17 +01:00 with its own restore point `...0004`. It ran about 5 minutes after the primary success, but it is a copy, not a primary backup.

The remaining history for this VM is older successful primary runs on 2026-12-23 and 2026-12-22. Note that a successful task and the resulting restore point only show creation — they don't by themselves prove a restore would succeed.