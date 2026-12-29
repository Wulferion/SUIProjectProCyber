I’ll check repository utilization and availability, then trace the affected repositories to their configured jobs and workload memberships.
## Repository requiring attention

**`LAB-OFFSITE` is both over 80% utilized and offline.**

| Repository | Type | Availability | Used / Capacity | Utilization | Free space |
|---|---|---|---:|---:|---:|
| **LAB-OFFSITE** | S3Compatible | **Offline** | 504 / 512 GB | **98.44%** | **8 GB (1.56%)** |

## Jobs and workloads potentially affected

- **Job:** `Offsite Database Copy` — a backup-copy job targeting `LAB-OFFSITE`.
  - Configuration: **enabled**, with a continuous schedule.
  - Current runtime state: **Stopped**; this does not necessarily mean disabled.
  - Last recorded result: **Success** at **2026-12-25 02:12:06 +01:00**.
  - Future copy operations could be affected by both the offline state and the remaining 8 GB of free space.

- **Workload:** **`vm-db`** — VMware VM, configured size **100 GB**.
  - The copy job sources `Production VM Backup`, which includes `vm-db`, `vm-web`, and `vm-batch`.
  - However, the copy job explicitly **excludes `vm-web` and `vm-batch`**, leaving **`vm-db` as the effectively selected workload** under the current configuration.

The primary `Production VM Backup` job writes to **`LAB-PRIMARY`**, not `LAB-OFFSITE`, so its primary backups are **not directly exposed** to this repository condition. The exposure identified here is to **`vm-db`’s offsite backup copies**.

For comparison, `LAB-PRIMARY` is **online**, **35.18% utilized**, and has **1,327.5 GB free of 2,048 GB**, so it does not meet either threshold.