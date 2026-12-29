I'll look up `vm-db` and its backup history.


**Last successful primary backup task for `vm-db` finished at 2026-12-25 02:07:09.886 +01:00.**

| Field | Value |
|---|---|
| Job | Production VM Backup (job `30000000-…-0001`, type Backup) |
| Attempt | id `80000000-…-0003`, session `70000000-…-0003` |
| Type | Primary (`backup_kind: primary`) |
| Started | 2026-12-25 02:01:04.184 +01:00 |
| Finished | **2026-12-25 02:07:09.886 +01:00** |
| Result | Success (message: "Success") |
| Restore point created | `50000000-…-0003` (~2 GiB transferred) |

Two things worth noting so the timeline isn't misread:

- **A later primary attempt has not succeeded since.** At 2026-12-25 06:01:04 +01:00 the same job ran and **Failed** at 06:04:06 +01:00 with the Veeam message "Could not create VM snapshot" — no restore point was created.
- **A primary attempt is currently in progress** (state `Working`, started 2026-12-25 18:36:03.513 +01:00, 0 bytes transferred so far). The job-level state for Production VM Backup shows Running / last result Failed / 15% progress, and its next scheduled run is 2026-12-26 02:00:00 +01:00.

For completeness: the copy attempt from "Offsite Database Copy" (success, ended 2026-12-25 02:20:17.323 +01:00, restore point `50000000-…-0004`) is a **copy**, not a primary backup, so it is excluded from the answer above.

I did not check the availability of the repository holding restore point `50000000-…-0003`, so this identifies when the task finished successfully — not that a restore from it is verified.