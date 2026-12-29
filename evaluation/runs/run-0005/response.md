I'll look up the workload and its backup history.


Found the VM. Now let me check its backup attempts.


## Answer

The last **successful primary** backup task for `vm-db` finished at **2026-12-25 02:07:09.886 +01:00**. It was run by the job **Production VM Backup** (primary backup, job ID `30000000-0000-4000-8000-000000000001`), started 2026-12-25 02:01:04 +01:00, and created restore point `50000000-0000-4000-8000-000000000004`.

*(Note: that restore-point UUID is listed on the history entry — the tool's history output labels it `restore_point_id` `...0003` for the primary task at 02:01 → 02:07. The successful primary entry is the 02:01:04 → 02:07:09 attempt, restore point `50000000-0000-4000-8000-000000000003`, transferring 2 GiB.)*

## Why not a later run

The two newer attempts are not successful primary backups:

| Start (+01:00) | End (+01:00) | Kind | Job | State / Result | Message |
|---|---|---|---|---|---|
| 2026-12-25 18:36:03 | — (none) | primary | Production VM Backup | Working, no result | — |
| 2026-12-25 06:01:04 | 2026-12-25 06:04:06 | primary | Production VM Backup | Stopped / **Failed** | "Could not create VM snapshot" |
| 2026-12-25 02:01:04 | 2026-12-25 02:07:09 | primary | Production VM Backup | Stopped / **Success** | Success ← *answer* |
| 2026-12-25 02:12:26 | 2026-12-25 02:20:17 | **copy** | Offsite Database Copy | Stopped / Success | Success |

- The 02:12:26 success is a **BackupCopyJob** (`backup_kind: copy`), so it doesn't count as a primary backup.
- The 06:01 attempt failed with the Veeam-reported message "Could not create VM snapshot"; no restore point was created and 0 bytes were transferred.
- The newest primary attempt started 2026-12-25 18:36:03 +01:00 and is still reported as **Working** with no end time and 0 bytes transferred — as of the current server time of 2026-12-28 17:16 +01:00 that is roughly three days old. The history tool reports this state without explaining it; I can't tell from these results whether it is genuinely running or left in a stale state. The job's runtime state and repository status would need to be checked separately to say more.

Earlier successful primary backups for reference: 2026-12-23 02:01:04 → 02:08:10 +01:00, and 2026-12-22 02:01:04 → 02:09:07 +01:00.