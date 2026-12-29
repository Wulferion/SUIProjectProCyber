# Stale restore points on online repositories (as of Dec 26, 2026 02:08 +01:00)

Reference time: **2026-12-26T02:08 +01:00** → 24 h cutoff is **2026-12-25T02:08 +01:00**. Repository online states are from this snapshot: **LAB-PRIMARY online**, **LAB-OFFSITE offline**.

## VMs with a newest online point older than 24 hours

| VM | Newest point on an online repo | Created (+01:00) | Age at 02:08 | Job |
|---|---|---|---|---|
| **vm-db** | Increment, "Production VM Backup", LAB-PRIMARY | 2026-12-25 02:06:18 | ~24 h 1 m 41 s ⚠️ | Production VM Backup |

vm-db is the only VM matching the criteria. Its newest point overall is newer (2026-12-25 02:19:12), but it lives on **LAB-OFFSITE**, which is offline in this snapshot, so it does not count as recoverable on an online repository.

vm-web's newest (and only) point — 2026-12-25 02:09:40 on LAB-PRIMARY — is ~23 h 58 m old, just under the 24 h cutoff, so it is **not** flagged (it crosses the threshold a couple of minutes after the reference time).

## VMs without any restore point

| VM | Notes |
|---|---|
| **vm-batch** | No restore points recorded on the connected server. |

## Context worth checking

- **Production VM Backup** (→ LAB-PRIMARY) is currently **Running at 15%** with `last_result: Failed` from its 2026-12-25 18:35 run — the previous nightly attempt failed, which is likely why vm-db's newest primary point is marginal.
- **Offsite Database Copy** (→ LAB-OFFSITE) is **Stopped**; LAB-OFFSITE is also offline and 98.4% full (8 GB free of 512 GB).

Note: a point sitting on an online repository with allowed restore operations advertised doesn't prove a restore will succeed — I haven't validated recoverability.