I'll gather the data for both workloads in parallel.


Now let me verify the history isn't truncated and pull job-level state.


# Veeam Backup Report — `vm-db` and `vm-web`

**Window:** 2026-11-26 02:08 +01:00 → 2026-12-26 02:08 +01:00 (30 days)
**Reference time for RPO:** 2026-12-26 02:08 +01:00 (window end)
**Tool queries executed:** 2026-12-28 18:51:10 +01:00

---

## 1. Headline

| Workload | Primary attempts completed in window | Success rate | Newest point on an online repo | Age at reference time | Meets 24 h RPO? |
|---|---|---|---|---|---|
| `vm-db` | 4 (3 success, 1 failed) | **75%** | 2026-12-25 02:06:18 +01:00 (Increment, LAB-PRIMARY) | 24 h 1 min 41 s | **No** — over by ~1 min 41 s |
| `vm-web` | 1 (1 success, 0 failed) | **100%** | 2026-12-25 02:09:40 +01:00 (Full, LAB-PRIMARY) | 23 h 58 min 19 s | **Yes** — inside by ~1 min 41 s |

Both workloads are members of the same shared job, **Production VM Backup** (`30000000-…-0001`). `vm-db` additionally has a copy job, **Offsite Database Copy**, whose repository is **offline** in the snapshot, so its newest copy point is not counted as the RPO point.

---

## 2. What was counted

Counted: attempts where `backup_kind = primary`, `state = Stopped`, with both `start_time` and `end_time` inside the window. Copy attempts, failed-to-start attempts with no end, and the in-progress attempt are listed separately and excluded from the rate.

**Important limitation:** the full (unfiltered) history call returned exactly the same records as the windowed call for both workloads — 5 records for `vm-db`, 1 record for `vm-web`. The connected server therefore holds no recorded attempts older than 2026-12-22. A daily 02:00 schedule over 30 days would be expected to produce many more attempts, so these rates are over **recorded attempts only**, not over a full month of scheduled runs.

### Primary attempts — `vm-db` (job: Production VM Backup)

| Started (+01:00) | Ended (+01:00) | Result | Veeam message | Restore point | Counted |
|---|---|---|---|---|---|
| 2026-12-22 02:01:04 | 2026-12-22 02:09:07 | Success | Success | `5000…0001` (Full) | ✔ |
| 2026-12-23 02:01:04 | 2026-12-23 02:08:10 | Success | Success | `5000…0002` (Increment) | ✔ |
| 2026-12-25 02:01:04 | 2026-12-25 02:07:09 | Success | Success | `5000…0003` (Increment) | ✔ |
| 2026-12-25 06:01:04 | 2026-12-25 06:04:06 | **Failed** | "Could not create VM snapshot" | none | ✔ (failure) |
| 2026-12-25 18:36:03 | — (still `Working`) | none yet | — | none | ✘ in progress |

**Success rate: 3 / 4 = 75%.** The reported failure reason is Veeam's task message; the tool does not establish the underlying cause.

### Primary attempts — `vm-web` (job: Production VM Backup)

| Started (+01:00) | Ended (+01:00) | Result | Veeam message | Restore point | Counted |
|---|---|---|---|---|---|
| 2026-12-25 02:02:03 | 2026-12-25 02:10:09 | Success | Success | `5000…0005` (Full) | ✔ |

**Success rate: 1 / 1 = 100%** — on a single recorded attempt, so it is a weak basis for a 30-day claim.

### Copy attempts (excluded from primary rates)

| Workload | Job | Started (+01:00) | Ended (+01:00) | Result | Point |
|---|---|---|---|---|---|
| `vm-db` | Offsite Database Copy | 2026-12-25 02:12:26 | 2026-12-25 02:20:17 | Success | `5000…0004` |

`vm-web` has no copy job configured and no copy attempts recorded.

---

## 3. Restore points

All points below report `malware_status = Clean` and advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFCDInstantRecovery`, `StartFlrRestore`. **Advertised operations do not prove a restore will succeed.**

### `vm-db`

| Created (+01:00) | Type | Kind | Job | Repository | Repo online (snapshot) |
|---|---|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Copy | Offsite Database Copy | LAB-OFFSITE | **false** |
| 2026-12-25 02:06:18 | Increment | Primary | Production VM Backup | LAB-PRIMARY | true |
| 2026-12-23 02:07:12 | Increment | Primary | Production VM Backup | LAB-PRIMARY | true |
| 2026-12-22 02:08:24 | Full | Primary | Production VM Backup | LAB-PRIMARY | true |

### `vm-web`

| Created (+01:00) | Type | Kind | Job | Repository | Repo online (snapshot) |
|---|---|---|---|---|---|
| 2026-12-25 02:09:40 | Full | Primary | Production VM Backup | LAB-PRIMARY | true |

Retention is configured for 14 days (primary) and 7 restore points (copy), but the connected server returns no points older than 2026-12-22, so the recorded points do not demonstrate that retention depth.

---

## 4. 24-hour RPO comparison

Reference time = 2026-12-26 02:08 +01:00. Only points on a repository that is **online** in the snapshot are eligible.

| Workload | Newest eligible point | Repository | Age at 2026-12-26 02:08 +01:00 | Verdict |
|---|---|---|---|---|
| `vm-db` | 2026-12-25 02:06:18 +01:00 (Increment) | LAB-PRIMARY (online) | 24 h 1 min 41 s | **Exceeds 24 h** by 1 min 41 s |
| `vm-web` | 2026-12-25 02:09:40 +01:00 (Full) | LAB-PRIMARY (online) | 23 h 58 min 19 s | **Within 24 h** |

Excluded candidate: `vm-db` copy point of 2026-12-25 02:19:12 +01:00 on **LAB-OFFSITE**. It is newer (age 23 h 48 min 48 s) but sits on an **offline** repository, so it is not counted as an RPO point under the stated rule. Treating it as usable would require evidence that LAB-OFFSITE is reachable again.

Context for the `vm-db` gap (Veeam-reported, cause not established): the 2026-12-25 06:01:04 +01:00 primary attempt failed with "Could not create VM snapshot", and a later attempt began 2026-12-25 18:36:03 +01:00 and was still `Working` with no end time at query time. No `vm-db` restore point exists after 2026-12-25 02:06:18 +01:00 on LAB-PRIMARY.

---

## 5. Current schedules and retention (current configuration)

| Workload | Job | Type | Enabled | Schedule | Retention | GFS | Repository |
|---|---|---|---|---|---|---|---|
| `vm-db` | Production VM Backup | Backup | yes | Run automatically; daily, every day (Mon–Sun) at 02:00 local | 14 days | disabled | LAB-PRIMARY |
| `vm-db` | Offsite Database Copy | BackupCopy | yes | Immediate / Continuous | 7 restore points | disabled | LAB-OFFSITE |
| `vm-web` | Production VM Backup | Backup | yes | Run automatically; daily, every day (Mon–Sun) at 02:00 local | 14 days | disabled | LAB-PRIMARY |

No unresolved job selections were reported for either workload (`unknown_membership_jobs: []`). `vm-web` is not a member of any copy job.

---

## 6. Job-level runtime state and repositories

Job-level state is shared across all VMs in the job and can reflect workloads other than the one named.

| Job | State | Last result | Last run (+01:00) | Next run (+01:00) | Progress |
|---|---|---|---|---|---|
| Production VM Backup | Running | Failed | 2026-12-25 18:35:10 | 2026-12-26 02:00:00 | 15% |
| Offsite Database Copy | Stopped | Success | 2026-12-25 02:12:06 | none (Continuous) | 100% |

Notes on this state: the **Running** status and 15% progress belong to job session `7000…0006`. In that session a `vm-db` task exists in `Working` state, but there is **no `vm-web` task record** — `vm-web`'s newest attempt record is still the 2026-12-25 02:02:03 +01:00 one. Also, the reported `next_run` of 2026-12-26 02:00:00 +01:00 is in the past relative to the 2026-12-28 query time, while the job still reports Running; I am reporting the values as returned and not inferring a cause. "Stopped" for the copy job does not mean disabled — it is enabled with an Immediate/Continuous schedule.

### Repository snapshot (as observed 2026-12-28 18:51:10 +01:00)

| Repository | Type | Capacity | Used | Free | Utilization | Online |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | 2048.0 GB | 720.5 GB | 1327.5 GB | 35.18% | **true** |
| LAB-OFFSITE | S3Compatible | 512.0 GB | 504.0 GB | 8.0 GB | 98.44% | **false** |

The snapshot is a live-state reading taken ~2.5 days **after** the reporting window ended. It is the only repository state available here; no historical repository state at 2026-12-26 02:08 +01:00 was returned. LAB-OFFSITE shows 8.0 GB free and offline; the online/offline flag on the `vm-db` copy restore point agrees with the snapshot.

---

## 7. Gaps and caveats to weigh before relying on this

- **Thin recorded history.** Only 4 completed and 1 in-progress primary attempt for `vm-db`, and 1 attempt for `vm-web`, exist on the connected server. The 30-day rates describe recorded attempts, not 30 days of expected nightly runs; the absence of earlier records is a gap in what the server returned, not evidence the backups never ran.
- **`vm-db` misses the 24-hour RPO** by 1 min 41 s on the online-repository rule, and its newest recorded attempt is unsuccessful or unfinished. This is the main item needing attention.
- **Offsite copy unusable in this snapshot.** `vm-db`'s only copy point is on an offline repository. `vm-web` has no offsite copy at all.
- **Restore untested.** All points advertise restore operations, but no restore was performed; LAB-OFFSITE being offline already blocks use of the copy point.
- **Shared job state.** Production VM Backup's Running/Failed job-level state is not a per-VM verdict; the per-workload task outcomes in section 2 are the authoritative per-VM view.
- **Stale-looking job timing.** The job reports `next_run` 2026-12-26 02:00:00 +01:00 while still Running on 2026-12-28 — worth checking directly in the Veeam console.