**`vm-db` and `vm-web` miss the 24-hour RPO. `vm-batch` has no restore point on an online repository—no restore points are recorded for it at all—so it is listed separately.**

At the reference time **2026-12-26 03:00:00 +01:00**, the 24-hour RPO cutoff is **2026-12-25 03:00:00 +01:00**. Ages below use restore-point creation time.

### Oldest qualifying newest point first

| Rank | VM | Newest point on an online repository | Age at reference time | Repository | Source |
|---:|---|---|---:|---|---|
| 1 | **vm-db** | 2026-12-25 02:06:18.865 +01:00 | **24h 53m 41.135s** | LAB-PRIMARY | Production VM Backup — Increment |
| 2 | **vm-web** | 2026-12-25 02:09:40.794 +01:00 | **24h 50m 19.206s** | LAB-PRIMARY | Production VM Backup — Full |

Both points predate the cutoff, so neither VM has a point on an online repository within the required 24-hour window.

### VMs with no such point

| VM | Finding | RPO implication |
|---|---|---|
| **vm-batch** | No recorded restore points and no recorded backup attempts. It is configured in **Production VM Backup**. | No point within the 24-hour window; age cannot be calculated. |

### Repository-state filter

- **LAB-PRIMARY:** online — points counted.
- **LAB-OFFSITE:** offline — points excluded.
- `vm-db` has a later **Offsite Database Copy** point created **2026-12-25 02:19:12.164 +01:00**, but it is on offline **LAB-OFFSITE**, so it was not used for the ranking.

An in-progress `vm-db` primary-backup attempt started **2026-12-25 18:36:03.514 +01:00** and has no recorded restore point, so it does not change the result. This is a point-freshness assessment, not proof that any listed point is recoverable.