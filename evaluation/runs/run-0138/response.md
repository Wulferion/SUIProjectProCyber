I'll start by resolving both workloads and gathering the repository snapshot.


Both workloads resolved. Now pulling history, restore points, and policy for each.


Now let me check job-level runtime state and the configured job details to separate job state from per-VM task outcomes.


# Veeam Backup Report — `vm-db` and `vm-web`

**Window:** 2026-11-26 02:08 +01:00 → 2026-12-26 02:08 +01:00 (30 days)
**Reference time for RPO:** 2026-12-26 02:08 +01:00
**Source:** connected Veeam tools; all timestamps as reported, all at +01:00

---

## 1. Headline findings

| | `vm-db` | `vm-web` |
|---|---|---|
| Recorded primary attempts started **and** finished in window | 4 (3 success, 1 failed) | 1 (1 success) |
| Primary success rate (recorded, finished) | **75%** | **100%** |
| Recorded copy attempts | 1 (1 success) | none configured |
| Restore points on record | 4 (3 primary + 1 copy) | 1 (primary) |
| Newest point on an **online** repository | 2026-12-25 02:06:18 +01:00 | 2026-12-25 02:09:40 +01:00 |
| Age at reference time | 24 h 01 m 41 s — **outside 24 h** | 23 h 58 m 19 s — **within 24 h** |
| Has a copy job? | Yes (`Offsite Database Copy`) | **No** |

Both workloads are members of the same enabled job, `Production VM Backup`, which was **Running** at snapshot time with its last completed result recorded as **Failed**.

---

## 2. Success rates — recorded primary attempts

**Definition used:** attempts with `backup_kind = primary`, `state = Stopped`, and both `start_time` and `end_time` inside the window. Copy attempts are reported separately and are **not** counted in the primary rate.

### `vm-db`

| Attempt | Job | Start | End | Result | Restore point |
|---|---|---|---|---|---|
| `…000006` | Production VM Backup | 2026-12-25 06:01:04 | 2026-12-25 06:04:06 | **Failed** — "Could not create VM snapshot" | none |
| `…000003` | Production VM Backup | 2026-12-25 02:01:04 | 2026-12-25 02:07:09 | Success | `…0003` |
| `…000002` | Production VM Backup | 2026-12-23 02:01:04 | 2026-12-23 02:08:10 | Success | `…0002` |
| `…000001` | Production VM Backup | 2026-12-22 02:01:04 | 2026-12-22 02:09:07 | Success | `…0001` |

**3 of 4 = 75%.** The failure message is as Veeam reported it; no cause is inferred here. Note the failed attempt began at 06:01, not in the job's configured 02:00 daily slot — the tools do not show why it ran then.

Excluded from the rate: attempt `…000007`, started 2026-12-25 18:36:03, `state = Working`, **no end time and no result** — in progress, so neither success nor failure.

### `vm-web`

| Attempt | Job | Start | End | Result | Restore point |
|---|---|---|---|---|---|
| `…000004` | Production VM Backup | 2026-12-25 02:02:03 | 2026-12-25 02:10:09 | Success | `…0005` |

**1 of 1 = 100%.** Its only recorded attempts in the window are this one — no failure was recorded for `vm-web`. It has **no attempt yet in the session currently running** for the shared job, so its outcome in that run is not yet known.

### Copy attempt (separate from primary)

| Workload | Attempt | Job | Start | End | Result | Point / repo |
|---|---|---|---|---|---|---|
| `vm-db` | `…000005` | Offsite Database Copy | 2026-12-25 02:12:26 | 2026-12-25 02:20:17 | Success | `…0004` on LAB-OFFSITE |

Combined primary rate across both workloads: 4 of 5 recorded finished attempts = **80%**.

---

## 3. Restore points on record

| Point | Workload | Type | Created | Job | Repository | Repo online | Malware |
|---|---|---|---|---|---|---|---|
| `…0004` | vm-db | Full | 2026-12-25 02:19:12 | Offsite Database Copy (**copy**) | LAB-OFFSITE | **false** | Clean |
| `…0003` | vm-db | Increment | 2026-12-25 02:06:18 | Production VM Backup (primary) | LAB-PRIMARY | true | Clean |
| `…0002` | vm-db | Increment | 2026-12-23 02:07:12 | Production VM Backup (primary) | LAB-PRIMARY | true | Clean |
| `…0001` | vm-db | Full | 2026-12-22 02:08:24 | Production VM Backup (primary) | LAB-PRIMARY | true | Clean |
| `…0005` | vm-web | Full | 2026-12-25 02:09:40 | Production VM Backup (primary) | LAB-PRIMARY | true | Clean |

**Distinctions that matter here:**

- `vm-db`'s **newest** point is a **copy** on LAB-OFFSITE, and that repository is offline. Its newest point on an online repository is `…0003`, an increment depending on the chain rooted at the 2026-12-22 Full `…0001` — all three primary points are on LAB-PRIMARY.
- `vm-web` has exactly **one** point on record, a Full, on LAB-PRIMARY. Any restore of `vm-web` depends on that single point and that single repository; there is no copy to fall back on.
- Every point advertises `StartEntireVmRestore`, instant recovery and FLR, and all are Clean. These are **advertised operations only** — I did not verify that any restore would succeed.

---

## 4. Current schedules and retention (configuration, not runtime state)

**`Production VM Backup`** — type Backup, **enabled**, repository LAB-PRIMARY. Applies to both workloads.

- **Schedule:** runs automatically, daily every day at **02:00** local time.
- **Retention:** **14 days**.
- **GFS:** disabled (no weekly/monthly/yearly long-term retention).
- **Members:** `vm-db` (100 GB), `vm-web` (20 GB), `vm-batch` (40 GB); templates excluded from incremental.

**`Offsite Database Copy`** — type BackupCopy, **enabled**, repository LAB-OFFSITE. Applies to **`vm-db` only**.

- **Schedule:** `Immediate` / continuous schedule mode; `next_run` is null.
- **Retention:** **7 restore points**.
- **GFS:** disabled; transaction-log copy disabled.
- **Source:** job `Production VM Backup`, with `vm-web` and `vm-batch` explicitly **excluded**.

So `vm-web` is backed up by the primary job but has **no copy job at all**. There is no unresolved job membership for either workload.

**Job-level runtime state at snapshot time** (`Production VM Backup`, affecting all three member VMs):

- `status: Running`, `progress_percent: 15`, session `…000006` started 2026-12-25 18:36:03
- `last_result: Failed`, `last_run: 2026-12-25 18:35:10`
- `next_run: 2026-12-26 02:00:00 +01:00`

This is **job-level** state and can be driven by other members (`vm-batch` is in the same job and outside this report's scope), so it does not by itself establish a per-VM outcome for the current run. Per-workload evidence: `vm-db`'s task in that session is `Working` with no result yet; `vm-web` has no task recorded in that session. No attempt with a 2026-12-26 start time appears in the returned history, even though `next_run` sits 8 minutes before the reference time. The tools do not state why.

---

## 5. 24-hour RPO comparison

**Method:** age of the newest restore point whose repository is **online**, measured from the reference time 2026-12-26 02:08 +01:00, compared with a 24-hour target. Points on repositories reported offline are excluded. The 02:00 daily schedule is consistent with a 24-hour target.

| Workload | Newest point on an online repo | Repository | Age at 2026-12-26 02:08 +01:00 | 24 h target |
|---|---|---|---|---|
| `vm-db` | `…0003`, Increment, 2026-12-25 02:06:18 | LAB-PRIMARY | **24 h 01 m 41 s** | **Missed** by ~1 m 41 s |
| `vm-web` | `…0005`, Full, 2026-12-25 02:09:40 | LAB-PRIMARY | **23 h 58 m 19 s** | **Met** by ~1 m 41 s |

Both results sit within two minutes of the 24-hour line, so both are marginal in opposite directions.

**Excluded from the measure:** `vm-db`'s point `…0004` (2026-12-25 02:19:12) would be 23 h 48 m 48 s old — inside 24 hours — but it is on LAB-OFFSITE, which the snapshot reports offline, so it is not usable for RPO purposes as defined here.

**Equivalent check:** no point for `vm-db` was created after 2026-12-25 02:08 +01:00; `vm-web`'s point was created at 02:09:40, 1 m 40 s after that instant. Both framings agree.

---

## 6. Repository snapshot

States as returned by the repository listing at report time; the per-point `repository_online` flags are consistent with this.

| Repository | Type | Capacity | Used | Free | Utilization | Online |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | 2048.0 GB | 720.5 GB | 1327.5 GB | 35.18% | **true** |
| LAB-OFFSITE | S3Compatible | 512.0 GB | 504.0 GB | 8.0 GB | 98.44% | **false** |

Both workloads' primary points live on LAB-PRIMARY, which is online with ample free space. LAB-OFFSITE holds `vm-db`'s only copy point and is **offline and nearly full**. Because the copy job is continuous-mode and `vm-web` is excluded from it, `vm-web` has no offsite protection at all, and `vm-db`'s offsite copy is currently on an unavailable repository.

---

## 7. Gaps and limits of this report

- **Recorded attempts only.** The history returned 5 rows for `vm-db` and 1 for `vm-web` across a 30-day window, while `Production VM Backup` is configured to run daily at 02:00 (~30 runs in 30 days). The success rates above are rates over the **attempts the tools returned**, not a verified count of every scheduled run. I cannot tell from these tools whether earlier runs were omitted, aged out, or never occurred.
- **In-progress work is unresolved.** `vm-db` attempt `…000007` and the shared job were still running at snapshot time; their outcomes are unknown, and `vm-web`'s outcome for that session is not yet recorded.
- **Recoverability not tested.** Advertised restore operations, Clean malware status, and an online repository do not establish that a restore will succeed. No restore or mount was attempted.
- **Copy state unverified.** LAB-OFFSITE is offline, so the current integrity and availability of `vm-db`'s copy point `…0004` cannot be confirmed from this snapshot.