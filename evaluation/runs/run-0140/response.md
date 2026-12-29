I'll start by locating these workloads and pulling the environment snapshot.


Found both VMs. Now pulling history, restore points, policies, and job configuration.


# Veeam Backup Report — `vm-db` and `vm-web`

**Window:** 2026-11-26 02:08 +01:00 → 2026-12-26 02:08 +01:00 (30 days, bounds exclusive on attempt start)
**Reference time (RPO):** 2026-12-26 02:08 +01:00
**Server snapshot:** 2 jobs, 2 repositories

## 1. Headline answers

| Question | `vm-db` | `vm-web` |
|---|---|---|
| Primary attempts completed in window | 3 success / 1 failed = **75.0%** | 1 success / 0 failed = **100.0%** |
| Primary attempts still running (excluded) | 1 | 0 |
| Restore points recorded | 4 (3 primary, 1 copy) | 1 (primary) |
| Newest point on an **online** repository | LAB-PRIMARY, 2026-12-25 02:06:18 +01:00 | LAB-PRIMARY, 2026-12-25 02:09:40 +01:00 |
| Age at reference time | **24 h 01 m 42 s** | **23 h 58 m 20 s** |
| Inside the 24-hour RPO window? | **No — over by 1 m 42 s** | **Yes — by 1 m 40 s** |

Combined, 4 of 5 completed primary attempts succeeded (80.0%).

## 2. Success rates — what was counted

Counted: attempts with `backup_kind = primary` on job `Production VM Backup` that both **started and finished** inside the window.

Excluded, and why:
- `vm-db` attempt `80000000-…-0007` — started 2026-12-25 18:36:03 +01:00, state `Working`, no `end_time`, no result, 0 bytes transferred. **In progress at the reference time — not a completed outcome.**
- `vm-db` attempt `80000000-…-0005` — success 2026-12-25 02:12:26 → 02:20:17 +01:00, but `backup_kind = copy` on job `Offsite Database Copy`. **A copy, not a primary attempt.**

### `vm-db` primary attempts

| Start (+01:00) | End (+01:00) | Result | Message (as reported) | Point | Bytes |
|---|---|---|---|---|---|
| 2026-12-22 02:01:04 | 02:09:07 | Success | Success | `…0001` | 21.47 GB |
| 2026-12-23 02:01:04 | 02:08:10 | Success | Success | `…0002` | 3.22 GB |
| 2026-12-25 02:01:04 | 02:07:09 | Success | Success | `…0003` | 2.15 GB |
| 2026-12-25 06:01:04 | 06:04:06 | **Failed** | `Could not create VM snapshot` | none | 0 |
| 2026-12-25 18:36:03 | — | *Working* | — | none | 0 |

The 06:01 failure is reported as `Could not create VM snapshot`. That is Veeam's task message; the tools do not establish why the snapshot failed.

### `vm-web` primary attempts

| Start (+01:00) | End (+01:00) | Result | Message | Point | Bytes |
|---|---|---|---|---|---|
| 2026-12-25 02:02:03 | 02:10:09 | Success | Success | `…0005` | 4.29 GB |

### Gap worth flagging
Both VMs are on a daily 02:00 schedule, yet the window contains only 3 successful `vm-db` primary runs (Dec 22, 23, 25) and 1 for `vm-web` (Dec 25). No attempt of any result is recorded for 2026-11-26 → 2026-12-21, and none for Dec 24 — far fewer than a daily schedule would produce over 30 days. The returned history does not explain the gaps; I can't tell from these tools whether those attempts were never created, aged out, or are missing from the record.

## 3. Recovery points

All points report `malware_status = Clean` and advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFCDInstantRecovery`, `StartFlrRestore`. Advertised operations are a capability listing, not evidence that a restore would succeed.

### `vm-db`

| Point | Type | Created (+01:00) | Job | Kind | Repository | Repo online |
|---|---|---|---|---|---|---|
| `…0004` | Full | 2026-12-25 02:19:12 | Offsite Database Copy | Copy | LAB-OFFSITE | **No** |
| `…0003` | Increment | 2026-12-25 02:06:18 | Production VM Backup | Primary | LAB-PRIMARY | Yes |
| `…0002` | Increment | 2026-12-23 02:07:12 | Production VM Backup | Primary | LAB-PRIMARY | Yes |
| `…0001` | Full | 2026-12-22 02:08:24 | Production VM Backup | Primary | LAB-PRIMARY | Yes |

### `vm-web`

| Point | Type | Created (+01:00) | Job | Kind | Repository | Repo online |
|---|---|---|---|---|---|---|
| `…0005` | Full | 2026-12-25 02:09:40 | Production VM Backup | Primary | LAB-PRIMARY | Yes |

The Dec 22 full for `vm-db` is the oldest point present; primary retention is configured for 14 days, but the recorded point set is much shorter than that. No point is recorded between Dec 23 and Dec 25 for either VM, and `vm-web` has exactly one point in the entire 30-day window.

## 4. Current schedules and retention (configuration, not history)

| Job | Type | Enabled | Schedule | Retention | GFS | Repository | Confirmed members |
|---|---|---|---|---|---|---|---|
| Production VM Backup | Backup | Yes | Automatic, daily every day at 02:00 local | Days × 14 | Disabled | LAB-PRIMARY | `vm-db`, `vm-web` |
| Offsite Database Copy | BackupCopy | Yes | Immediate / Continuous | Restore points × 7 | Disabled | LAB-OFFSITE | `vm-db` |

- `vm-web` has **no copy job** — its only configured protection is `Production VM Backup`. Its membership list contains no unresolved selections.
- `vm-db` appears in both jobs, so its copy retention (7 points) applies only to LAB-OFFSITE; only 1 copy point currently exists there.

### Job-level runtime state vs workload-level outcomes

| Job | Status | last_result | last_run (+01:00) | next_run (+01:00) | Progress |
|---|---|---|---|---|---|
| Production VM Backup | Running | Failed | 2026-12-25 18:35:10 | 2026-12-26 02:00:00 | 15% |
| Offsite Database Copy | Stopped | Success | 2026-12-25 02:12:06 | not scheduled (`null`) | 100% |

Per the tool's caveat, job-level state can reflect other VMs in the same job. The currently Running job corresponds to the in-progress `vm-db` attempt that has not yet recorded a result, while `last_result = Failed` reflects the most recent completed job result. "Stopped" on the copy job is not the same as disabled — that job is enabled with an Immediate/Continuous schedule and no next-run time.

## 5. 24-hour RPO comparison

**Window:** 2026-12-25 02:08 +01:00 → 2026-12-26 02:08 +01:00. **Counted:** the newest restore point per VM whose repository was reported **online** in the snapshot.

| VM | Newest online-repo point | Age at 2026-12-26 02:08 +01:00 | Within 24 h? |
|---|---|---|---|
| `vm-db` | `…0003` @ 2026-12-25 02:06:18, LAB-PRIMARY | 24 h 01 m 42 s | **No** (misses by 1 m 42 s) |
| `vm-web` | `…0005` @ 2026-12-25 02:09:40, LAB-PRIMARY | 23 h 58 m 20 s | Yes (margin 1 m 40 s) |

Both VMs sit right on the 24-hour boundary — the comparison turns on the repository filter and on the exact reference time.

**Why the newer `vm-db` point doesn't count:** `…0004` (2026-12-25 02:19:12 +01:00, Full, copy) is about 13 minutes newer than `…0003`, and would have put `vm-db` inside the window at 23 h 48 m 48 s. But it lives on LAB-OFFSITE, which the snapshot reports **offline**, so it is excluded. Its `allowed_operations` still list restore operations — an online/reachable repository and advertised operations are not proof of recoverability, and that point cannot be treated as usable while the repository is offline.

**Why the running attempt doesn't help `vm-db`:** the attempt that started 2026-12-25 18:36:03 +01:00 (7 h 31 m 57 s before the reference time) has produced no restore point and 0 bytes transferred at snapshot time, so no point exists to narrow the gap.

## 6. Repository states (snapshot)

| Repository | Type | Online | Capacity | Used | Free | Utilized |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | Yes | 2048.0 GB | 720.5 GB | 1327.5 GB | 35.18% |
| LAB-OFFSITE | S3Compatible | **No** | 512.0 GB | 504.0 GB | 8.0 GB | 98.44% |

LAB-OFFSITE is both offline and nearly full (8 GB free, 98.44% used) in this snapshot; it holds `vm-db`'s only copy point, and the copy job is configured Immediate/Continuous but has no `next_run` recorded.

## 7. What these tools do not establish

- **No cause for the Dec 25 06:01 failure.** Only Veeam's task message (`Could not create VM snapshot`) is available.
- **No cause for the sparse history** relative to the daily 02:00 schedule, including the absence of any record from 2026-11-26 to 2026-12-21.
- **No restorability conclusion.** Points are listed with `Clean` malware status and advertised operations; no restore or verification was run here.
- **Repository states are point-in-time** from the snapshot at 2026-12-26 02:08 +01:00 and may have changed since.