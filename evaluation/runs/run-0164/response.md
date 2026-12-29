**Answer: only `vm-db`** has its newest restore point on an online repository more than 24 hours old as of the snapshot (2026‑12‑26 02:08 +01:00).

Reference state at the snapshot:
- Repositories: **LAB-PRIMARY** = online; **LAB-OFFSITE** = offline.
- Known VMs on the server: `vm-db`, `vm-web`, `vm-batch`.

## VMs with a stale online-repository restore point

| VM | Newest point on online repo (LAB‑PRIMARY) | Age at 2026‑12‑26 02:08 +01:00 | Job |
|---|---|---|---|
| **vm-db** | 2026‑12‑25 02:06:18 +01:00 (Increment, "Production VM Backup") | ~24 h 02 m — **over 24 h** | Production VM Backup |

Note: vm-db has a newer point (2026‑12‑25 02:19:12 +01:00, "Offsite Database Copy"), but it lives on **LAB-OFFSITE, which is offline**, so it doesn't count toward the online-repository newest point.

## VMs just under the threshold

| VM | Newest point (LAB‑PRIMARY) | Age at reference | Notes |
|---|---|---|---|
| vm-web | 2026‑12‑25 02:09:40 +01:00 (Full) | ~23 h 58 m | Only 1 recorded point; misses the 24 h cutoff by ~2 minutes |

## VMs without any restore point

| VM | Status |
|---|---|
| **vm-batch** | No restore points recorded at all |

## Context worth flagging

- **Production VM Backup** (primary, daily 02:00, → LAB‑PRIMARY) shows `last_result: Failed` at 2026‑12‑25 18:35 +01:00 and was **in progress at 15%** when the snapshot was taken; its next run was scheduled for 2026‑12‑26 02:00. In‑progress attempts produce no restore points, which is consistent with the stale points on both vm-db and vm-web.
- **Offsite Database Copy** is stopped (last success 2026‑12‑25 02:12) and its target LAB‑OFFSITE is offline at 98.4% utilized.

Caveat: allowed restore operations and an online repository don't guarantee a restore will succeed, and the running job's outcome could change vm-web's picture by the next check.