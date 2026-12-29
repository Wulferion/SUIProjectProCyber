I'll start by gathering the infrastructure snapshot: backup jobs, repositories, and overall health. These are independent lookups.
I have the snapshot. Two repositories: **LAB-PRIMARY** (online) and **LAB-OFFSITE** (offline). Now I need the VMs covered by these jobs. Let me pull the job configurations.
Known VMs (from job includes/excludes): **vm-db**, **vm-web**, **vm-batch**. Let me pull restore points and backup status for each, since the question is about the newest point's age on an online repository.
The restore point creation times for vm-db and vm-web are early morning (02:xx), so their age relative to 03:00 the next day is clearly over 24h. Let me verify the "in progress" vm-db session hasn't produced a newer point and confirm there's nothing more recent. I have enough evidence, but let me double-check vm-db's backup history to be certain the running session (started 18:36 Dec 25) hasn't yielded a newer restore point than the 02:06 one.
## RPO report — as of 2026‑12‑26 03:00 +01:00

**Reference time:** 2026‑12‑26T03:00:00+01:00 · **24h RPO cutoff:** a point older than 2026‑12‑25T03:00:00+01:00 misses the target.

**Repository states (from snapshot):**
- **LAB-PRIMARY** (WinLocal) — **online** → counts
- **LAB-OFFSITE** (S3‑compatible) — **offline** → excluded (points on it don't count toward recoverability)

Known VMs come from the "Production VM Backup" job includes (vm‑db, vm‑web, vm‑batch). The "Offsite Database Copy" copy job only targets vm‑db (vm‑web/vm‑batch are excluded from it).

### VMs missing the 24‑hour RPO (ranked oldest point first)

| Rank | VM | Newest point on an online repo | Created (+01:00) | Age vs 03:00 Dec 26 | Job |
|---|---|---|---|---|---|
| 1 | **vm-db** | Increment, LAB-PRIMARY | 2026-12-25 02:06:18 | **24 h 53 m** | Production VM Backup (primary) |
| 2 | **vm-web** | Full, LAB-PRIMARY | 2026-12-25 02:09:40 | **24 h 50 m** | Production VM Backup (primary) |

Notes:
- **vm-db**'s newest *overall* point is a Full on the offline LAB-OFFSITE at 02:19:12 Dec 25 — excluded because that repo is offline. Its newest *online* point is the 02:06:18 Dec 25 increment. A "Working" primary session started 18:36:03 Dec 25 has produced no restore point yet, so it doesn't change the ranking.
- Both misses are marginal (~24 h 50 m–53 m): each VM's last successful daily run at ~02:0x Dec 25 fell just short of the 24h window by the 03:00 reference time.

### VMs with no point on any repository (listed separately)

| VM | Restore points | Latest primary backup |
|---|---|---|
| **vm-batch** | None on any repository | None — never backed up (no attempts recorded) |

vm-batch is configured in "Production VM Backup" but has **no restore points at all**, online or offline, and no recorded backup attempt — so it isn't just missing the RPO, it has never produced a recovery point.

**Caveat:** These are point-creation ages only. An online repository and advertised restore operations don't by themselves confirm a restore will succeed.