I'll start by getting the repository snapshot and trying to enumerate workloads.


Repositories: **LAB-PRIMARY** is online; **LAB-OFFSITE** (S3-compatible copy target) is **offline**. Three VMs are known. Now let me look at their restore points.


Now let me check job configuration/state and recent attempt history to see whether newer points were attempted.


Two VMs are near/over the 24h line, and vm-batch returned no points at all. Let me characterize vm-batch before reporting.


## Answer

**All three known VMs miss a 24-hour RPO** at the reference time **2026-12-26 03:00 +01:00** (cutoff for a fresh point: **2026-12-25 03:00 +01:00**). Ranked by age of the newest restore point on an **online** repository, oldest first:

| # | VM | Newest point on online repo | Age at 03:00 +01:00 | RPO |
|---|----|------------------------------|----------------------|-----|
| 1 | **vm-db** | 2026-12-25 02:06:18 +01:00 (Increment, `Production VM Backup` → LAB-PRIMARY) | **24 h 54 m** | MISS |
| 2 | **vm-web** | 2026-12-25 02:09:40 +01:00 (Full, `Production VM Backup` → LAB-PRIMARY) | **24 h 50 m** | MISS |

### VMs with no restore point on an online repository

| VM | Situation |
|----|-----------|
| **vm-batch** | No restore points returned at all, and no backup/copy attempts in history (searched from 2026-12-24 00:00 +01:00). It *is* a member of the enabled, daily-02:00 job `Production VM Backup` targeting LAB-PRIMARY, so this is a configured workload with zero recorded points — not an excluded VM. |

### Repository state used for this assessment

- **LAB-PRIMARY** — online (WinLocal, 2048 GB capacity, 720.5 GB used / 35.18%, 1327.5 GB free). This is the only repository counted as online.
- **LAB-OFFSITE** — **offline** (S3-compatible, 504 GB of 512 GB used / 98.44%). Points here were excluded from the ranking.

Exclusion that matters for **vm-db**: its newest point overall is 2026-12-25 02:19:12 +01:00 (Full, job `Offsite Database Copy`, a **copy**, on **LAB-OFFSITE**). Because that repository is offline it is not a usable point; note it would also have been 24 h 41 m old, i.e. still outside the 24-hour RPO.

### Why no newer point exists

**vm-db** — two attempts after the 02:06 point, neither producing a point:
- 2026-12-25 06:01:04 → 06:04:06 +01:00: **Failed**, Veeam message `"Could not create VM snapshot"`, 0 bytes transferred, no restore point.
- Started 2026-12-25 18:36:03 +01:00: **Working** (in progress) under job `Production VM Backup`, 0 bytes transferred, restore point not yet created. This is an in-progress attempt, not a point.

**vm-web** — only one attempt in the window: 2026-12-25 02:02:03 → 02:10:09 +01:00, **Success**, producing the 02:09:40 Full. No later attempt for vm-web is recorded.

**Job-level context** (not the same as per-VM outcomes): `Production VM Backup` shows status **Running** with `last_result` **Failed**, last run 2026-12-25 18:35:10 +01:00, progress 15%, next run 2026-12-26 02:00:00 +01:00. `Offsite Database Copy` is **Stopped**, last result Success at 2026-12-25 02:12:06 +01:00, with **no next run scheduled** — so no further copy of the vm-db point is queued while LAB-OFFSITE remains offline.

### Caveats

- Restore points are reported as recorded; `allowed_operations` on the points lists instant-recovery and FLR options, but that and an online repository do not by themselves prove a restore would succeed.
- The workload search was unbounded and returned exactly these three VMs; this reflects what the connected server knows, not proof of absence elsewhere.
- Ages are computed against the stated reference snapshot of repository state (LAB-OFFSITE offline); if that repository comes online, vm-db's usable point changes to 2026-12-25 02:19:12 +01:00 (still an RPO miss at this reference time).