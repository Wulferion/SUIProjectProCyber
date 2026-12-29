As of **2026-12-26 02:08:00 +01:00**, the 24-hour cutoff is **2026-12-25 02:08:00 +01:00**. Using the newest restore point **on an online repository** for each VM:

### Older than 24 hours

| VM | Newest online-repository point | Repository | Source job | Age at reference time |
|---|---|---|---|---:|
| **vm-db** | 2026-12-25 02:06:18.865441 +01:00 — Increment | **LAB-PRIMARY** (online) | Production VM Backup | **24h 1m 41s** |

`vm-db` has a newer copy restore point at **2026-12-25 02:19:12.164321 +01:00**, but it is on **LAB-OFFSITE**, which was **offline** in the snapshot, so it does not affect this result.

### Not older than 24 hours

- **vm-web** — newest online point: **2026-12-25 02:09:40.794018 +01:00**, Full, on **LAB-PRIMARY**, from **Production VM Backup**. Age: **23h 58m 19s**.

### VMs without a restore point

- **vm-batch** — no recorded restore points were returned.

The three known VMs checked were `vm-db`, `vm-web`, and `vm-batch`. Repository states are those reported in the restore-point snapshot; an online state does not itself prove recoverability.