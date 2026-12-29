**Only `vm-db` qualifies**, when restore points are first filtered to repositories marked **online** in the snapshot and the newest remaining point is selected for each VM.

**Reference time:** 2026-12-26 02:08:00 +01:00  
**More-than-24-hours cutoff:** created before 2026-12-25 02:08:00 +01:00

| VM | Newest restore point on an online repository | Repository state | Age at reference time | Source |
|---|---|---|---|---|
| **vm-db** | 2026-12-25 02:06:18.865441 +01:00 | **LAB-PRIMARY — online** | **24h 1m 41s** | Increment; `Production VM Backup`; point ID `50000000-0000-4000-8000-000000000003` |

`vm-db` also has a newer copy point at **2026-12-25 02:19:12.164321 +01:00**, but it is on **LAB-OFFSITE**, which the snapshot marks **offline**, so it was excluded.

### Other known VMs

- **`vm-web` — does not qualify:** its newest online-repository point is on **LAB-PRIMARY**, created **2026-12-25 02:09:40.794018 +01:00**, only **23h 58m 19s** old at the reference time.
- **`vm-batch` — no restore point:** the restore-point lookup returned no recorded points.

Repository state and advertised restore operations do not, by themselves, prove that a restore will succeed.