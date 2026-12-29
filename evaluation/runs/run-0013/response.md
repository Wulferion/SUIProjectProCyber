The last successful **primary** backup of `vm-db` finished at **2026-12-25 02:07:09 (+01:00)**.

Details:
- Job: **Production VM Backup** (primary backup job)
- Ran 2026-12-25 02:01:04 → 02:07:09 (+01:00), result: Success
- Restore point created: `50000000-0000-4000-8000-000000000003` (~2 GB transferred)

Two things to note:
- A primary backup started at **2026-12-25 18:36:03 (+01:00)** is currently still **in progress** (no result yet).
- The attempt just before the successful one — at 06:01 (+01:00) on 2026-12-25 — **failed** with "Could not create VM snapshot".
- The successful run at 02:12–02:20 (+01:00) was the **Offsite Database Copy** (a copy job, not a primary backup), so it doesn't count here.