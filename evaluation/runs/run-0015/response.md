The last successful **primary** backup for `vm-db` finished on **2026-12-25 at 02:07:09 (+01:00)**, run by the "Production VM Backup" job (session started at 02:01:04, ~6 minutes duration, restore point `50000000-0000-4000-8000-000000000003`).

Worth noting for context:

| Time (+01:00) | Type | Result | Detail |
|---|---|---|---|
| 2026-12-25 02:01 → 02:07 | Primary | ✅ Success | Last successful primary backup |
| 2026-12-25 02:12 → 02:20 | Copy (Offsite Database Copy) | ✅ Success | Copy job, not a primary backup |
| 2026-12-25 06:01 → 06:04 | Primary | ❌ Failed | "Could not create VM snapshot" |
| 2026-12-25 18:36 → (still running) | Primary | 🔄 In progress | Currently working |

So since the successful run early on Dec 25, the next primary attempt failed with a snapshot error, and another primary backup is currently in progress. If you need the recovery point from the last successful primary backup, it's `50000000-0000-4000-8000-000000000003` (2026-12-25 02:07).