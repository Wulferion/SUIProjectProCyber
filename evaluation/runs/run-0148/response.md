I'll gather the data for both workloads. Let me start with the independent lookups.
# Backup Report — `vm-db` & `vm-web`

**Reporting window:** 2026-11-26 02:08 +01:00 → 2026-12-26 02:08 +01:00 (30 days)
**Reference time for RPO:** 2026-12-26 02:08:00 +01:00
**Repository states:** snapshot taken at report generation (see Repository Snapshot below)

---

## 1. Success Rate — Recorded Primary Attempts

Only attempts with `backup_kind: primary` that both **started and finished** inside the window are counted. In-progress and copy attempts are excluded and listed separately.

| Workload | Primary attempts (started & finished) | Succeeded | Failed | Success rate |
|---|---:|---:|---:|---:|
| `vm-db` | 4 | 3 | 1 | **75.0%** |
| `vm-web` | 1 | 1 | 0 | **100.0%** |

### `vm-db` — in-window primary attempts

| Start (+01:00) | End (+01:00) | Job | Result | Message |
|---|---|---|---|---|
| 2026-12-22 02:01:04 | 2026-12-22 02:09:07 | Production VM Backup | Success | Success |
| 2026-12-23 02:01:04 | 2026-12-23 02:08:10 | Production VM Backup | Success | Success |
| 2026-12-25 02:01:04 | 2026-12-25 02:07:09 | Production VM Backup | Success | Success |
| 2026-12-25 06:01:04 | 2026-12-25 06:04:06 | Production VM Backup | **Failed** | "Could not create VM snapshot" |

### `vm-web` — in-window primary attempts

| Start (+01:00) | End (+01:00) | Job | Result |
|---|---|---|---|
| 2026-12-25 02:02:03 | 2026-12-25 02:10:09 | Production VM Backup | Success |

### Excluded from the rate

| Workload | Attempt | Why excluded |
|---|---|---|
| `vm-db` | Started 2026-12-25 18:36:03, Production VM Backup | **Still `Working`** — no end time, so it neither finished in nor outside the window |
| `vm-db` | 2026-12-25 02:12:26 → 02:20:17, Offsite Database Copy | `backup_kind: copy`, not a primary attempt |

---

## 2. Recorded Restore Points

| Workload | Points recorded | On online repository | On offline repository | Types | Malware status |
|---|---:|---:|---:|---|---|
| `vm-db` | 4 | 3 | 1 | 2 Full, 2 Increment | All Clean |
| `vm-web` | 1 | 1 | 0 | 1 Full | Clean |

### `vm-db` restore points (newest first)

| Created (+01:00) | Type | Source job | Repository | Repository online |
|---|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Offsite Database Copy | LAB-OFFSITE | **No** |
| 2026-12-25 02:06:18 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-23 02:07:12 | Increment | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-22 02:08:24 | Full | Production VM Backup | LAB-PRIMARY | Yes |

### `vm-web` restore points

| Created (+01:00) | Type | Source job | Repository | Repository online |
|---|---|---|---|---|
| 2026-12-25 02:09:40 | Full | Production VM Backup | LAB-PRIMARY | Yes |

All points advertise `StartEntireVmRestore`, `StartFCDInstantRecovery`, `StartViVMInstantRecovery` and `StartFlrRestore`. **Advertised operations and an online repository do not confirm a restore will succeed.**

---

## 3. Current Schedules and Retention

Membership reflects current configuration, not backup history.

| Workload | Job | Type | Enabled | Schedule | Retention | GFS | Target repository |
|---|---|---|---|---|---|---|---|
| `vm-db` | Production VM Backup | Backup | Yes | Automatic, daily 02:00 local, every day | **14 days** | Disabled | LAB-PRIMARY |
| `vm-db` | Offsite Database Copy | Backup Copy | Yes | Continuous / immediate | **7 restore points** | Disabled | LAB-OFFSITE |
| `vm-web` | Production VM Backup | Backup | Yes | Automatic, daily 02:00 local, every day | **14 days** | Disabled | LAB-PRIMARY |

No unresolved job selections were reported for either workload.

**Schedule vs. observed activity:** `Production VM Backup` is configured to run daily at 02:00, but no attempt is recorded for `vm-db` on 2026-12-24, and `vm-web` has only a single recorded attempt (2026-12-25) across the 30-day window. This report can only state what is recorded on the connected server; it does not explain the gap.

---

## 4. 24-Hour RPO Comparison

**Method:** for each workload, the newest recorded restore point whose repository was online in the snapshot, compared against the reference time 2026-12-26 02:08:00 +01:00. The 24-hour lookback boundary is **2026-12-25 02:08:00 +01:00**.

| Workload | Newest point on an online repository | Created (+01:00) | Repository | Age at reference time | Inside 24-h lookback? |
|---|---|---|---|---|---|
| `vm-web` | Full — Production VM Backup | 2026-12-25 02:09:40 | LAB-PRIMARY (online) | **23 h 58 m 19 s** (~86,299 s) | Yes, by ~1 m 41 s |
| `vm-db` | Increment — Production VM Backup | 2026-12-25 02:06:18 | LAB-PRIMARY (online) | **24 h 01 m 41 s** (~86,501 s) | **No** — ~1 m 41 s outside |

**Notes on the comparison:**

- **`vm-db`:** its absolute newest point (2026-12-25 02:19:12, LAB-OFFSITE) is on a repository that is **offline** in the snapshot, so it was not eligible. The newest eligible point therefore sits just *outside* the strict 24-hour boundary. Against the requested 24-hour RPO target, `vm-db` has **no qualifying recovery point on an online repository** — a near miss of roughly 101 seconds.
- **`vm-web`:** qualifies, with about 1 minute 41 seconds to spare. This is a thin margin: one missed nightly run would push it past 24 hours.
- `vm-db`'s in-progress attempt (started 2026-12-25 18:36:03, still `Working`) had produced no restore point as of the snapshot and contributes nothing to RPO.

---

## 5. Repository Snapshot

| Repository | Type | Capacity | Used | Free | Utilization | Online |
|---|---|---:|---:|---:|---:|---|
| LAB-PRIMARY | WinLocal | 2,048.0 GB | 720.5 GB | 1,327.5 GB | 35.18% | **Yes** |
| LAB-OFFSITE | S3Compatible | 512.0 GB | 504.0 GB | 8.0 GB | 98.44% | **No** |

LAB-OFFSITE — the target of `Offsite Database Copy`, holding `vm-db`'s most recent restore point — is offline in the snapshot and at 98.44% utilization with only 8.0 GB free. That point is not currently available for restore from that repository.

---

## Summary

| Metric | `vm-db` | `vm-web` |
|---|---|---|
| Primary success rate (in-window, completed) | 75.0% (3/4) | 100.0% (1/1) |
| Restore points recorded | 4 | 1 |
| Points on online repository | 3 of 4 | 1 of 1 |
| Schedule | Daily 02:00 + continuous copy | Daily 02:00 |
| Retention | 14 days / 7 restore points | 14 days |
| 24-h RPO met | **No** (24 h 01 m 41 s; newest online point 1 m 41 s outside window) | **Yes** (23 h 58 m 19 s) |

**Items worth checking:** the one `vm-db` failure Veeam reported as "Could not create VM snapshot"; the missing 2026-12-24 run for `Production VM Backup`; the still-running `vm-db` attempt with no end time; and the offline, near-full LAB-OFFSITE repository holding `vm-db`'s newest restore point.