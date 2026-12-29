Here's the picture for `vm-db` (VMware VM in `vcenter.lab.example/LabDC/Production`), all times in +01:00:

**Latest completed attempt — failed**
- Job: **Production VM Backup** (primary backup)
- Ran 2026-12-25 06:01:04 → 06:04:06
- Result: **Failed** — Veeam reported: *"Could not create VM snapshot"*
- No restore point was created (0 bytes transferred)

Note: there is also an attempt **currently in progress** (started 2026-12-25 18:36:03, same job), so a newer result may come.

**Last successful primary backup**
- 2026-12-25 02:01:04 → 02:07:09, same job, result Success
- Produced restore point `50000000-…-03` (creation time 2026-12-25 02:06:18), an **incremental**, malware status Clean, on repository **LAB-PRIMARY** (online)

**Recovery points Veeam lists**

| Restore point | Created | Type | Job / kind | Repository | Repository online |
|---|---|---|---|---|---|
| 50000000-…-04 | 2026-12-25 02:19:12 | Full | Offsite Database Copy (copy) | LAB-OFFSITE | ❌ No |
| 50000000-…-03 | 2026-12-25 02:06:18 | Increment | Production VM Backup (primary) | LAB-PRIMARY | ✅ Yes |
| 50000000-…-02 | 2026-12-23 02:07:12 | Increment | Production VM Backup (primary) | LAB-PRIMARY | ✅ Yes |
| 50000000-…-01 | 2026-12-22 02:08:24 | Full | Production VM Backup (primary) | LAB-PRIMARY | ✅ Yes |

Every restore point advertises the same operations: **Entire VM restore, vFCD/Instant Recovery (FCD and VADP), and file-level (FLR) restore**.

Two caveats worth noting:
- The **offsite copy** is listed but its repository (LAB-OFFSITE) is currently **offline**, so that restore point isn't reachable right now.
- These are the operations Veeam advertises; that doesn't by itself prove a restore will succeed.

So today's recovery candidate is the 2026-12-25 02:06 increment on LAB-PRIMARY, backed by the 2026-12-22 full in the same chain — with roughly a ~16-hour data gap if you had to restore from it (the failing 06:01 run created nothing).