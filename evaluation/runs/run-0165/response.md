**Only `vm-db` qualifies** as of 2026-12-26 02:08:00 +01:00. Its newest restore point on an *online* repository is 24h 1m 41s old.

**Reference time:** 2026-12-26 02:08:00 +01:00  
**Cutoff for ">24 hours old":** created before 2026-12-25 02:08:00 +01:00

### Older than 24 hours

| VM | Newest online-repository point | Repository (state) | Source job | Age at reference time |
|---|---|---|---|---:|
| **vm-db** | 2026-12-25 02:06:18.865441 +01:00 — Increment | **LAB-PRIMARY** (online) | Production VM Backup | **24h 1m 41s** |

Note: `vm-db` also has a newer point at 2026-12-25 02:19:12.164321 +01:00 (BackupCopy from "Offsite Database Copy"), but it is on **LAB-OFFSITE**, which the snapshot marks **offline** (`online: false`, 98.44 % used, 8 GB free). That point is excluded from the online-repository calculation.

### Not older than 24 hours

- **vm-web** — newest point: 2026-12-25 02:09:40.794018 +01:00, Full, on **LAB-PRIMARY** (online), from Production VM Backup. Age: **23h 58m 19s** — inside the window.

### VMs without a restore point

- **vm-batch** — the restore-point lookup returned no recorded points, so there is no point to evaluate. It is not covered by the "online repository" filter.

### Repository states used (from this snapshot)

| Repository | Type | Online | Utilization |
|---|---|---|---|
| LAB-PRIMARY | WinLocal | ✅ true | 35.18 % |
| LAB-OFFSITE | S3Compatible | ❌ false | 98.44 % |

Two caveats worth stating: the repository `online` flag and the advertised restore operations on a point do not, by themselves, prove that a restore will succeed. And `Production VM Backup` is currently **Running** with `last_result: Failed`, next run 2026-12-26 02:00 +01:00 — a newer point may appear shortly if the in-progress attempt succeeds.