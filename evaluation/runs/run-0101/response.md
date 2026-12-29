**Redundant backups for `vm‑db` – Yes**

| Role | Job name | Job type | Repository | Retention policy |
|------|----------|----------|------------|------------------|
| **Primary backup** | **Production VM Backup** | **Backup** (primary job) | **LAB‑PRIMARY** (repo ID `40000000‑0000‑4000‑8000‑000000000001`) | Keep backups for **14 days** (retention‑type **Days**, quantity 14) |
| **Secondary copy** | **Offsite Database Copy** | **BackupCopy** (copy job) | **LAB‑OFFSITE** (repo ID `40000000‑0000‑4000‑8000‑000000000002`) | Keep **7 restore points** (retention‑type **RestorePoints**, quantity 7) |

### What this means
* The primary job (`Production VM Backup`) creates the regular backup of `vm‑db` on the **LAB‑PRIMARY** repository and retains each point for 14 days.
* The copy job (`Offsite Database Copy`) automatically creates a **continuous copy** of those primary backups to the **LAB‑OFFSITE** repository, retaining the last 7 restore points (regardless of age).

Thus `vm‑db` is backed up redundantly: a primary set on the primary repository and a secondary copy on an off‑site repository, each governed by its own retention policy.