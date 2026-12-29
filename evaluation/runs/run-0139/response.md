I'll start by locating both workloads and pulling the repository snapshot.


Both workloads found. Now pulling history, restore points, and policy for each.


Both workloads resolved. Let me add job-level runtime state so the report separates configuration from runtime and task outcomes.


# Veeam Backup Report — `vm-db` and `vm-web`

**Reporting window:** 2026-11-26 02:08:00 +01:00 → 2026-12-26 02:08:00 +01:00 (30 days, bounds treated as exclusive by the history query)
**Reference time for the 24-hour RPO comparison:** 2026-12-26 02:08:00 +01:00 (window end)
**Scope:** `vm-db` (VMware, `vm-1201`) and `vm-web` (VMware, `vm-1202`), both in `LabDC\Production`
**Data collected:** server clock at query time was 2026-12-28 18:46:19 +01:00 (Europe/Prague), i.e. after the window end

---

## 1. Answer at a glance

| Item | `vm-db` | `vm-web` |
|---|---|---|
| Recorded primary attempts that started **and** finished in window | 4 | 1 |
| Success rate (primary, finished in window) | **75.0 %** (3 / 4) | **100 %** (1 / 1) |
| Primary failures in window | 1 — "Could not create VM snapshot" | 0 |
| Attempts excluded from the rate | 1 still `Working` (no end time) | 0 |
| Copy attempts in window | 1 (Success, `Offsite Database Copy`) | 0 |
| Restore points recorded | 4 (3 primary, 1 copy) | 1 (primary) |
| Newest point on an **online** repository | `…0003`, 2026-12-25 02:06:18 +01:00 | `…0005`, 2026-12-25 02:09:40 +01:00 |
| Age of that point at the reference time | 24 h 01 m 41 s | 23 h 58 m 19 s |
| Within a 24-hour RPO at the reference time? | **No — over by 1 m 41 s** | **Yes** |

---

## 2. Primary backup success rates

Counted: workload-level task outcomes from `Production VM Backup` (`30000000-…-0001`, `backup_kind: primary`) whose **start and end** both fall inside the window. Copy attempts and unfinished attempts are excluded and listed separately.

### `vm-db` — 3 Success / 1 Failed = 75.0 %

| Result | Started (+01:00) | Finished (+01:00) | Transferred | Restore point | Veeam message |
|---|---|---|---|---|---|
| Success | 2026-12-22 02:01:04.438 | 2026-12-22 02:09:07.251 | 20 GiB | `…0001` | Success |
| Success | 2026-12-23 02:01:04.418 | 2026-12-23 02:08:10.448 | 3 GiB | `…0002` | Success |
| Success | 2026-12-25 02:01:04.184 | 2026-12-25 02:07:09.886 | 2 GiB | `…0003` | Success |
| **Failed** | 2026-12-25 06:01:04.451 | 2026-12-25 06:04:06.895 | 0 | none | `Could not create VM snapshot` |

### `vm-web` — 1 Success / 0 Failed = 100 %

| Result | Started (+01:00) | Finished (+01:00) | Transferred | Restore point | Veeam message |
|---|---|---|---|---|---|
| Success | 2026-12-25 02:02:03.123 | 2026-12-25 02:10:09.741 | 4 GiB | `…0005` | Success |

### Excluded attempts

| Workload | Kind | State | Started (+01:00) | End | Job | Why excluded |
|---|---|---|---|---|---|---|
| `vm-db` | primary | `Working`, result not yet reported | 2026-12-25 18:36:03.514 | none | Production VM Backup | Started in window but never finished; 0 bytes transferred, no restore point. Not counted as success or failure. |
| `vm-db` | copy | Stopped / Success | 2026-12-25 02:12:26.271 | 2026-12-25 02:20:17.324 | Offsite Database Copy | Copy, not a primary attempt. Created point `…0004`. |

**Table note on these rates:** the server returned only 4 finished primary attempts for `vm-db` (2026-12-22 → 2026-12-25) and 1 for `vm-web` (2026-12-25) inside a 30-day window, although the job is scheduled daily. The percentages above describe exactly that returned set; they are not a measured 30-day reliability figure. No earlier attempts were returned and the tools do not explain why, so I am not attributing the gap to a cause.

---

## 3. Restore points recorded

All points below were created inside the window. Repository online state is from the repository snapshot (see §6).

### `vm-db`

| Point | Created (+01:00) | Type | Source backup | Job (type) | Repository | Repo online | Malware |
|---|---|---|---|---|---|---|---|
| `50000000-…-0004` | 2026-12-25 02:19:12.164 | Full | Offsite Database Copy | Offsite Database Copy (BackupCopy) | LAB-OFFSITE | **No** | Clean |
| `50000000-…-0003` | 2026-12-25 02:06:18.865 | Increment | Production VM Backup | Production VM Backup (Backup) | LAB-PRIMARY | Yes | Clean |
| `50000000-…-0002` | 2026-12-23 02:07:12.413 | Increment | Production VM Backup | Production VM Backup (Backup) | LAB-PRIMARY | Yes | Clean |
| `50000000-…-0001` | 2026-12-22 02:08:24.502 | Full | Production VM Backup | Production VM Backup (Backup) | LAB-PRIMARY | Yes | Clean |

### `vm-web`

| Point | Created (+01:00) | Type | Source backup | Job (type) | Repository | Repo online | Malware |
|---|---|---|---|---|---|---|---|
| `50000000-…-0005` | 2026-12-25 02:09:40.794 | Full | Production VM Backup | Production VM Backup (Backup) | LAB-PRIMARY | Yes | Clean |

Every listed point advertises `StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFCDInstantRecovery` and `StartFlrRestore`. That is an advertised capability only — it does not demonstrate that a restore would succeed, and no restore was tested here. The copy point `…0004` sits on LAB-OFFSITE, which the snapshot reports as **not online**, so it should not be treated as currently usable. Restore-point coverage is also thin relative to the schedules: the newest primary point for each VM dates to 2026-12-25, and nothing older than 2026-12-22 was returned for `vm-db`.

---

## 4. Current schedules and retention

| Job | Type | Enabled | Schedule | Retention | GFS | Repository |
|---|---|---|---|---|---|---|
| Production VM Backup (`30000000-…-0001`) — contains `vm-db`, `vm-web`, `vm-batch` | Backup (VSphereBackup) | Yes | Runs automatically, daily at **02:00** local, every day of the week | **14 days** (`Days`) | Disabled (weekly/monthly/yearly all off) | LAB-PRIMARY |
| Offsite Database Copy (`30000000-…-0002`) | BackupCopy | Yes | `Immediate` / `Continuous` | **7 restore points** (`RestorePoints`) | Disabled | LAB-OFFSITE |

- Membership: `Production VM Backup` includes `vm-db`, `vm-web` and `vm-batch`; template exclusion is enabled with *exclude from incremental*. `vm-web` and `vm-batch` are the only objects present.
- `Offsite Database Copy` draws from `Production VM Backup` and explicitly **excludes `vm-web` and `vm-batch`**, so in practice it copies `vm-db` only. Transaction-log copy is off.
- Both jobs are **enabled**. Enabled is a configuration fact; it is separate from runtime state below.

### Job-level runtime state (as observed at query time, 2026-12-28 18:46 +01:00)

| Job | Status | Last result | Last run (+01:00) | Next run (+01:00) | Progress |
|---|---|---|---|---|---|
| Production VM Backup | **Running** | Failed | 2026-12-25 18:35:10.473 | 2026-12-26 02:00:00 | 15 % |
| Offsite Database Copy | Stopped | Success | 2026-12-25 02:12:06.128 | none | 100 % |

Job-level state is not per-VM: the job's `Failed` last result reflects the job as a whole (the job also contains `vm-batch`), and the per-VM outcomes are those in §2. Two observations on the runtime data, reported without inferring cause: the job still reports `Running` at 15 % with a `next_run` of 2026-12-26 02:00 that is already earlier than the server's current clock, and its `last_run` (18:35:10) differs slightly from the in-progress task start (18:36:03). The copy job's Continuous schedule reports `next_run: null` while Stopped.

---

## 5. 24-hour RPO comparison

**Method.** Reference time = window end, 2026-12-26 02:08:00 +01:00. Compared window = 2026-12-25 02:08:00 +01:00 → 2026-12-26 02:08:00 +01:00. Only points on a repository reported **online** in the snapshot count; the newest such point per workload sets its recovery-point age (reference time minus point creation time).

| Workload | Newest point on online repo | Repository | Created (+01:00) | Age at reference time | Inside 24 h? |
|---|---|---|---|---|---|
| `vm-db` | `50000000-…-0003` (Increment, primary) | LAB-PRIMARY | 2026-12-25 02:06:18.865 | **24 h 01 m 41 s** | **No** — exceeds 24 h by 1 m 41 s |
| `vm-web` | `50000000-…-0005` (Full, primary) | LAB-PRIMARY | 2026-12-25 02:09:40.794 | **23 h 58 m 19 s** | Yes — 1 m 41 s of margin |

Excluded from the comparison: `vm-db` point `…0004` (2026-12-25 02:19:12.164, Offsite Database Copy) — newer than `…0003` by ~13 minutes, but on LAB-OFFSITE, which the snapshot reports offline, so it is not a usable recovery point on an online repository.

Context for `vm-db`: the two attempts after `…0003` produced no point — the 2026-12-25 06:01 attempt failed with "Could not create VM snapshot" and the 2026-12-25 18:36 attempt was still `Working` with 0 bytes transferred. Consequently the newest usable recovery point had already aged past 24 hours by the reference time.

---

## 6. Repository snapshot (as returned during this session)

| Repository | Type | Online | Capacity | Used | Free | Utilization |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | **Yes** | 2048.0 GB | 720.5 GB | 1327.5 GB | 35.18 % |
| LAB-OFFSITE | S3Compatible | **No** | 512.0 GB | 504.0 GB | 8.0 GB | 98.44 % |

Snapshot caveats: these states were read at query time (2026-12-28 18:46 +01:00), not as of the 2026-12-26 02:08 +01:00 reference time, so `LAB-OFFSITE` being offline is a current observation and does not establish that it was offline throughout the earlier window. `LAB-OFFSITE` is also 98.44 % full with only 8.0 GB free, which is worth flagging given the Continuous copy job targeting it. An online repository, we have not verified that any point on it is restorable.

---

## 7. Gaps and limitations in this report

1. **Sparse history for a daily schedule.** Only 4 finished primary attempts for `vm-db` and 1 for `vm-web` were returned inside the 30-day window; no attempts before 2026-12-22 and no copy attempts other than the single `vm-db` one on 2026-12-25 came back. Rates are computed strictly on the returned records. Why earlier records are absent is not stated by the tools.
2. **One attempt open.** `vm-db` primary attempt started 2026-12-25 18:36:03.514 +01:00 is `Working` with no result — an unknown, excluded from the rate. It is not a "still running now" judgment; it is simply unfinished as recorded.
3. **Failure cause not established.** `Could not create VM snapshot` is Veeam's reported message for that task; it does not by itself determine the underlying cause.
4. **Repository state is a live snapshot**, not a reconstruction of repository state during the window.
5. **Restorability untested.** Advertised restore operations and `Clean` malware status are reported attributes, not proof that a recovery would succeed.
6. **No files or charts produced.** This report is text only.