I'll gather the data for both workloads. Let me start by locating them and pulling their configuration, history, and restore points.


Found both workloads and the repository snapshot. Now let me pull the details for each.


Now let me get restore points, policies, and status for both workloads.


Now the job-level state and workload status summaries to separate configuration from runtime state.




# Veeam Backup Report — `vm-db` and `vm-web`

**Window:** 2026-11-25 02:08 → 2026-12-26 02:08 (Europe/Prague, +01:00)
**Reference time for RPO:** 2026-12-26 02:08:00 +01:00 (window end)
**Data pulled:** 2026-12-28 18:36 +01:00

---

## 1. Headline answer

| Workload | Primary attempts in window | Success rate | Newest point on an **online** repo | RPO vs 24 h at reference time |
|---|---|---|---|---|
| `vm-db` | 4 completed | **75% (3 of 4)** | 2026-12-25 02:06:18 +01:00 (LAB-PRIMARY) | **24 h 01 m 41 s — slightly over** |
| `vm-web` | 1 completed | **100% (1 of 1)** | 2026-12-25 02:09:40 +01:00 (LAB-PRIMARY) | **23 h 58 m 19 s — inside** |

Both workloads sit within about a minute of the 24-hour line, because the newest usable points are both from the 2026-12-25 02:00 run. `vm-db` has one recorded failure and one attempt still in progress; `vm-web` has no copy and only a single recorded attempt in the whole window.

---

## 2. Success rates — recorded primary attempts started *and* finished in the window

Counted: attempts with `backup_kind = primary` whose `start_time` and `end_time` both fall inside the window. Copy attempts and in‑progress attempts are excluded and listed separately.

### `vm-db` — job *Production VM Backup*, repo LAB-PRIMARY

| Started (+01:00) | Finished (+01:00) | Result | Restore point |
|---|---|---|---|
| 2026-12-22 02:01:04 | 2026-12-22 02:09:07 | Success | 50000000-…0001 (Full) |
| 2026-12-23 02:01:04 | 2026-12-23 02:08:10 | Success | 50000000-…0002 (Increment) |
| 2026-12-25 02:01:04 | 2026-12-25 02:07:09 | Success | 50000000-…0003 (Increment) |
| 2026-12-25 06:01:04 | 2026-12-25 06:04:06 | **Failed** | none |

- Failure message as reported by Veeam: **"Could not create VM snapshot"**. No restore point was produced. The message is what Veeam reported; this report does not attribute a cause.
- **Success rate: 3 / 4 = 75%**

### `vm-web` — job *Production VM Backup*, repo LAB-PRIMARY

| Started (+01:00) | Finished (+01:00) | Result | Restore point |
|---|---|---|---|
| 2026-12-25 02:02:03 | 2026-12-25 02:10:09 | Success | 50000000-…0005 (Full) |

- **Success rate: 1 / 1 = 100%**

### Excluded from the rates above

| Attempt | Workload | Reason excluded |
|---|---|---|
| 2026-12-25 18:36:03, state **Working**, no end time | `vm-db` | Still in progress — has not finished, so not counted in the rate |
| 2026-12-25 02:12:26 → 02:20:17, Success, 20 GiB | `vm-db` | `backup_kind = copy` (Offsite Database Copy), not a primary backup |

**Coverage note:** the history returned only the attempts listed above. No attempts are recorded for 2026-11-25 through 2026-12-21 for either workload, against a job configured to run daily. The report reflects what was recorded, not a claim about what happened outside the returned records.

---

## 3. Recovery points

All points below report `malware_status: Clean`. All advertise `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFCDInstantRecovery` and `StartFlrRestore` — advertised operations are not a guarantee that a restore will succeed.

### `vm-db` — 4 points

| Created (+01:00) | Type | Job | Kind | Repository | Repo online (snapshot) |
|---|---|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Offsite Database Copy | copy | LAB-OFFSITE | **false** |
| 2026-12-25 02:06:18 | Increment | Production VM Backup | primary | LAB-PRIMARY | true |
| 2026-12-23 02:07:12 | Increment | Production VM Backup | primary | LAB-PRIMARY | true |
| 2026-12-22 02:08:24 | Full | Production VM Backup | primary | LAB-PRIMARY | true |

The newest point overall for `vm-db` (02:19:12, copy) sits on an **offline** repository and is therefore not usable evidence of current recoverability.

### `vm-web` — 1 point

| Created (+01:00) | Type | Job | Kind | Repository | Repo online (snapshot) |
|---|---|---|---|---|---|
| 2026-12-25 02:09:40 | Full | Production VM Backup | primary | LAB-PRIMARY | true |

`vm-web` has **no copy restore points**. Its `latest_successful_copy` is null, and the copy job excludes it by name (see §4).

---

## 4. Current schedules and retention (configuration, not runtime state)

### Job 30000000-…0001 — *Production VM Backup* (Backup)

| Field | Value |
|---|---|
| Enabled | true |
| Schedule | Runs automatically; **daily at 02:00 local time, every day** (Mon–Sun) |
| Retention | **14 days** (`Days`, quantity 14) |
| GFS | Disabled (weekly, monthly, yearly all off) |
| Repository | LAB-PRIMARY |
| Included VMs | `vm-db`, `vm-web`, and `vm-batch` |
| Excludes | Templates excluded from incremental: enabled |

Both reported workloads share this single job, so their per‑VM results are not independent of `vm-batch`.

### Job 30000000-…0002 — *Offsite Database Copy* (BackupCopy)

| Field | Value |
|---|---|
| Enabled | true |
| Schedule | `Immediate`, mode **Continuous** |
| Retention | **7 restore points** (`RestorePoints`, quantity 7) |
| GFS | Disabled; `readEntireRestorePoint`: false |
| Repository | LAB-OFFSITE |
| Source | Job *Production VM Backup* |
| Excluded from source | `vm-web`, `vm-batch` |
| Transaction log copy | Disabled |

Effective scope of the copy job is therefore **`vm-db` only** — which matches `vm-web` having no copy points.

---

## 5. 24-hour RPO comparison

**Method:** reference time 2026-12-26 02:08:00 +01:00 (window end). For each workload, the newest restore point whose repository was **online in the repository snapshot** was selected; age was measured from its creation time to the reference time. Offline-repository points were excluded.

| Workload | Newest point on online repo | Repo | Age at reference time (2026-12-26 02:08:00 +01:00) | vs 24 h |
|---|---|---|---|---|
| `vm-db` | 2026-12-25 02:06:18.865 +01:00 | LAB-PRIMARY | 24 h 01 m 41 s | **1 m 41 s over** |
| `vm-web` | 2026-12-25 02:09:40.794 +01:00 | LAB-PRIMARY | 23 h 58 m 19 s | 1 m 41 s inside |

- Only one point (`vm-db` at 2026-12-25 02:19:12) was excluded by the online-repository rule.
- The job's `next_run` is 2026-12-26 02:00:00 +01:00, eight minutes before the reference time, and no attempt or restore point for either workload is recorded after the 2026-12-25 02:00 cycle (except the in‑progress `vm-db` attempt started 18:36:03 on Dec 25, which has produced no restore point). So the 24‑hour ages above are a direct consequence of no completed backup in that interval.
- `vm-db`'s copy point on LAB-OFFSITE is newer than its usable primary point, but that repository is offline, so it cannot be counted toward current RPO.

---

## 6. Repository snapshot

States below are as returned by the repository list at the time of collection.

| Repository | Type | Capacity | Used | Free | Utilization | Online |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | 2048.0 GB | 720.5 GB | 1327.5 GB | 35.18% | **true** |
| LAB-OFFSITE | S3Compatible | 512.0 GB | 504.0 GB | 8.0 GB | **98.44%** | **false** |

`LAB-OFFSITE` is both offline and nearly full (8 GB free), and it holds the only copy point for `vm-db`. An online repository does not by itself prove a restore will succeed; this table is availability, not a recoverability test.

---

## 7. Job-level runtime state (as snapshotted)

| Job | Status | Last result | Last run (+01:00) | Next run (+01:00) | Progress |
|---|---|---|---|---|---|
| Production VM Backup | **Running** | Failed | 2026-12-25 18:35:10 | 2026-12-26 02:00:00 | 15% |
| Offsite Database Copy | Stopped | Success | 2026-12-25 02:12:06 | *(null)* | 100% |

Caveats worth flagging:

- **Job state is job-wide.** The Failed `last_result` on *Production VM Backup` covers all three member VMs; `vm-web`'s own latest completed primary attempt is Success. Per‑VM outcomes are in §2.
- **The snapshot is stale relative to the collection time.** The snapshot was pulled 2026-12-28 18:36 +01:00, but the job still shows Running at 15% with `next_run` 2026-12-26 02:00:00 — a time already in the past. `vm-db`'s in‑progress attempt (started 2026-12-25 18:36:03) likewise has no end time. This report does not resolve whether that state is current; it is what the tools returned.
- `Offsite Database Copy` reporting Stopped with `next_run: null` is consistent with its `Immediate`/Continuous schedule design, not evidence of being disabled — it is `enabled: true`.
- The copy job's last reported success (2026-12-25 02:12:06) predates LAB-OFFSITE going offline in this snapshot, so its continue‑to‑run status says nothing about whether new copies are landing.

---

## 8. What this report does not establish

- **No restore was tested.** Restore eligibility and `Clean` malware status are recorded attributes, not verifiable recoverability.
- **`vm-web` has a single restore point and no offsite copy** — a single, non-redundant point on one repository.
- **Recorded history is sparse** versus the daily 02:00 schedule; the absence of attempts between 2026-11-25 and 2026-12-21 is a gap in what the tools returned and cannot be read either way.
- The cause of the `vm-db` snapshot failure and of the stalled Running job state is not in the returned data and is not inferred here.