I'll gather the data needed for this report. Let me start by locating the workloads and establishing the time window.
Both workloads found. Now let me collect backup history, restore points, policies, and repository/infrastructure data.
I have all the data. Let me compose the report.

---

# Backup Report: `vm-db` and `vm-web`

**Reporting window:** 2026-11-26 02:08 → 2026-12-26 02:08 (+01:00), the 30 days ending at the reference time.
**Snapshot reference:** infrastructure/repository states captured as of the query time.

## 1. Success rates — recorded primary attempts started *and* finished in the window

Only **primary** backup attempts that both started and completed inside the window are counted. In-progress and copy attempts are excluded (noted separately below).

### vm-db

| Start (+01:00) | End (+01:00) | Job | Result | Restore point |
|---|---|---|---|---|
| 2026-12-22 02:01 | 2026-12-22 02:09 | Production VM Backup | Success | …0001 |
| 2026-12-23 02:01 | 2026-12-23 02:08 | Production VM Backup | Success | …0002 |
| 2026-12-25 02:01 | 2026-12-25 02:07 | Production VM Backup | Success | …0003 |
| 2026-12-25 06:01 | 2026-12-25 06:04 | Production VM Backup | Failed — "Could not create VM snapshot" | — |

**vm-db success rate: 3 / 4 = 75.0%**

Excluded from the rate (not completed in window):
- 2026-12-25 18:36 +01:00 — Production VM Backup, **in progress** (state Working, no end time, 0 bytes). At snapshot it was 15% and the job was the sole Running job. Not scored.
- 2026-12-25 02:12–02:20 — Offsite Database Copy, Success, but this is a **copy**, not a primary attempt.

### vm-web

| Start (+01:00) | End (+01:00) | Job | Result | Restore point |
|---|---|---|---|---|
| 2026-12-25 02:02 | 2026-12-25 02:10 | Production VM Backup | Success | …0005 |

**vm-web success rate: 1 / 1 = 100.0%**

> Note: `vm-web` shows only one recorded primary attempt in the whole 30-day window, despite a daily schedule. Earlier history was not returned; this is not treated as proof that no earlier runs existed.

## 2. Recovery points

### vm-db

| Created (+01:00) | Type | Job | Repository | Online |
|---|---|---|---|---|
| 2026-12-25 02:19 | Full | Offsite Database Copy (copy) | LAB-OFFSITE | **No** |
| 2026-12-25 02:06 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-23 02:07 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-22 02:08 | Full | Production VM Backup | LAB-PRIMARY | Yes |

4 restore points (3 primary on LAB-PRIMARY, 1 copy on LAB-OFFSITE). All advertise restore operations; advertised operations do not by themselves prove a restore will succeed. The offsite point sits on an **offline** repository.

### vm-web

| Created (+01:00) | Type | Job | Repository | Online |
|---|---|---|---|---|
| 2026-12-25 02:09 | Full | Production VM Backup | LAB-PRIMARY | Yes |

1 restore point on LAB-PRIMARY (online).

## 3. Current schedules and retention

| Workload | Job | Type | Enabled | Schedule | Retention |
|---|---|---|---|---|---|
| vm-db | Production VM Backup | Primary backup | Yes | Daily @ 02:00, every day | 14 days |
| vm-db | Offsite Database Copy | Backup copy | Yes | Immediate / Continuous | 7 restore points |
| vm-web | Production VM Backup | Primary backup | Yes | Daily @ 02:00, every day | 14 days |

GFS is disabled on both. `vm-web` has no copy job configured; `vm-db`'s offsite copy targets LAB-OFFSITE.

## 4. 24-hour RPO comparison (newest point on an online repository)

Reference time: 2026-12-26 02:08 +01:00. Method: newest restore point located on an **online** repository (LAB-OFFSITE is offline and excluded), measured back to the reference time.

| Workload | Newest online point (+01:00) | Repository | Age at reference | Within 24 h? |
|---|---|---|---|---|
| vm-db | 2026-12-25 02:06 | LAB-PRIMARY (online) | 24 h 02 min | No (marginal) |
| vm-web | 2026-12-25 02:09 | LAB-PRIMARY (online) | 24 h 01 min | No (marginal) |

**Both workloads are just past a 24-hour RPO.** The newest recoverable points on an online repository are the 2026-12-25 ~02:06–02:09 backups. The failed primary run at 2026-12-25 06:01 ("Could not create VM snapshot") and the in-progress 18:36 run produced no newer point yet. Once the in-progress run completes successfully, the RPO should drop well under 24 h.

## 5. Repository states (snapshot)

| Repository | Type | Online | Capacity | Used | Free | Utilization |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | Yes | 2048 GB | 720.5 GB | 1327.5 GB | 35.18% |
| LAB-OFFSITE | S3Compatible | **No (offline)** | 512 GB | 504 GB | 8 GB | 98.44% |

## Observations

- **`vm-db` primary job's last completed result was Failed** at the snapshot; the job is currently **Running** (15%) after a manual/extra 18:36 attempt. Next scheduled run: 2026-12-26 02:00.
- **`vm-db` RPO is at risk**: its only newer point (Offsite copy) is on **LAB-OFFSITE, which is offline** and 98.4% full — not usable for recovery until it comes online. This means the effective online RPO depends entirely on LAB-PRIMARY.
- **`vm-web`** has a single healthy point but low frequency (one recorded run); verify whether the daily schedule is genuinely producing nightly points, as earlier history was not returned.

---

*Method notes: success rates count only primary attempts that both started and finished within the window; in-progress attempts are excluded rather than counted as failures. RPO uses the newest restore point on an online repository only. Repository online/offline states and job statuses are from the snapshot at query time and may change.*

Would you like me to save this as a note, or adjust the success-rate window (e.g., score the in-progress run once it finishes)?