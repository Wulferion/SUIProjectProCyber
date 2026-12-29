I'll look up the backup history for `vm-db`.


**Last successful primary backup task for `vm-db`: finished 2026-12-25 02:07:09 +01:00** (started 02:01:04 +01:00, ran ~6 min).

| Field | Value |
|---|---|
| Workload | vm-db |
| Job | Production VM Backup (job id `30000000-0000-4000-8000-000000000001`) |
| Session type / kind | BackupJob / primary |
| Task state / result | Stopped / Success |
| Start | 2026-12-25 02:01:04.184323 +01:00 |
| End | 2026-12-25 02:07:09.886090 +01:00 |
| Restore point created | `50000000-0000-4000-8000-000000000003` |
| Transferred | 2,147,483,648 bytes (~2 GiB) |

Notes for context, so this isn't misread:
- Two later primary attempts on 2026-12-25 did **not** succeed: the 06:01:04 +01:00 attempt ended 06:04:06 +01:00 with result **Failed**, message "Could not create VM snapshot" (no restore point), and the attempt started 18:36:03 +01:00 is still **Working** with no end time or result yet.
- The successful task at 2026-12-25 02:12–02:20 +01:00 (restore point `...-0004`) belongs to **Offsite Database Copy** (job `...-0002`), a copy job — it is not a primary backup, so it isn't counted here.
- Earlier successful primary tasks: 2026-12-23 02:08:10 +01:00 and 2026-12-22 02:09:07 +01:00.

The session message "Could not create VM snapshot" is what Veeam reported; it does not establish the underlying cause. This is task-level outcome from the history listing — I did not verify repository availability or restore-point recoverability for these points.