**Only `vm-db` qualifies**, using the reference time **Dec 26, 2026 at 02:08:00 +01:00** and the repository states recorded with the restore points. The cutoff is **Dec 25 at 02:08:00 +01:00**.

| VM | Newest restore point on an online repository | Repository | Age at reference time |
|---|---|---|---|
| **vm-db** | **Dec 25, 2026 at 02:06:18.865441 +01:00** — Increment, `Production VM Backup` | **LAB-PRIMARY** — online | **24h 1m 41s** |

`vm-db` has a newer copy restore point from **Dec 25 at 02:19:12.164321 +01:00**, but it is on **LAB-OFFSITE**, which the snapshot marks **offline**, so it does not count.

### Known VM without any restore point
- **vm-batch** — no recorded restore points.

### Known VM not exceeding 24 hours
- **vm-web** — newest online-repository point is **Dec 25 at 02:09:40.794018 +01:00** on **LAB-PRIMARY**, approximately **23h 58m 19s** old.

These are recorded restore points; an online repository does not by itself prove recoverability.