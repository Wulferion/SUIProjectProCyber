I'll start by gathering the workload data and repository snapshot.


Let me check the workload-level status summaries for completeness.


# Veeam Backup Report — `vm-db` and `vm-web`

**Reporting window:** 2026-11-26T02:08:00+01:00 → 2026-12-26T02:08:00+01:00 (30 days, ends at reference time **R = 2026-12-26T02:08:00+01:00**)
**Data retrieved:** 2026-12-28T18:39:28+01:00 (tool/snapshot time). All workload data below is from that snapshot, not a re-check now.
**Note on tool semantics:** Veeam's history filters are exclusive and I passed the window bounds converted to UTC (2026-11-26T01:08:00Z / 2026-12-26T01:08:00Z). No attempt in the results fell on a boundary.

---

## 1. Headline answers

| Question | `vm-db` | `vm-web` |
|---|---|---|
| Primary attempts started **and** finished in window | 4 | 1 |
| Successful / failed | 3 / 1 | 1 / 0 |
| **Success rate** | **75.0 %** | **100.0 %** |
| Recorded restore points (incl. offline) | 4 | 1 |
| Newest point on an **online** repository | 2026-12-25T02:06:18+01:00 (LAB-PRIMARY) | 2026-12-25T02:09:40+01:00 (LAB-PRIMARY) |
| Age of that point at R | 25 h 01 m 42 s | 23 h 58 m 20 s |
| **24 h RPO met at R?** | **No — missed by 1 m 42 s** | **Yes — margin 1 m 40 s** |

Both workloads sit within roughly two minutes of the 24-hour RPO line at the reference time, in opposite directions, so the verdicts are sensitive to the exact reference timestamp.

---

## 2. Primary attempt success rates

Counted: records with `backup_kind = primary` that both started and finished inside the window. Excluded: in-progress attempts (no end time) and `backup_kind = copy`. Transferred bytes and Veeam's task messages are as reported; messages do not establish cause.

**`vm-db`** — 3 of 4 succeeded

| Session start (+01:00) | End (+01:00) | State / Result | Veeam message | Restore point | Transferred |
|---|---|---|---|---|---|
| 2026-12-22T02:01:04 | 2026-12-22T02:09:07 | Stopped / Success | Success | `…0001` (Full) | 20.0 GiB |
| 2026-12-23T02:01:04 | 2026-12-23T02:08:10 | Stopped / Success | Success | `…0002` (Increment) | 3.0 GiB |
| 2026-12-25T02:01:04 | 2026-12-25T02:07:09 | Stopped / Success | Success | `…0003` (Increment) | 2.0 GiB |
| 2026-12-25T06:01:04 | 2026-12-25T06:04:06 | Stopped / **Failed** | `Could not create VM snapshot` | none | 0 B |

**`vm-web`** — 1 of 1 succeeded

| Session start (+01:00) | End (+01:00) | State / Result | Veeam message | Restore point | Transferred |
|---|---|---|---|---|---|
| 2026-12-25T02:02:03 | 2026-12-25T02:10:09 | Stopped / Success | Success | `…0005` (Full) | 4.0 GiB |

Combined across both workloads: 4 of 5 = 80.0 %.

**Not counted in the rates (with reasons)**
- `vm-db` 2026-12-25T18:36:03+01:00 — `Production VM Backup`, state **Working**, no end time, no restore point, 0 B. It started inside the window but has not finished, so it is an in-progress attempt, not a result. At the 2026-12-28 snapshot it was still `Working` (job progress 15 %).
- `vm-db` 2026-12-25T02:12:26 → 02:20:17+01:00 — `Offsite Database Copy`, **copy**, not primary. Succeeded and produced point `…0004`.

**Coverage caveat:** the in-window history returned nothing for either workload between 2026-11-26 and 2026-12-22, despite a daily 02:00 schedule configured for `Production VM Backup`. I am reporting the gap as returned by the tool; I cannot tell from these results whether earlier attempts exist beyond what the query returned.

---

## 3. Recorded restore points

All four `vm-db` points and the single `vm-web` point report `malware_status: Clean` and advertise `StartEntireVmRestore`, `StartFCDInstantRecovery`, `StartViVMInstantRecovery` and `StartFlrRestore`. Per Veeam's own caveats, advertised operations are not evidence that a restore will succeed.

**`vm-db`**

| Created (+01:00) | Type | Backup / Job | Job type | Repository | Repo online (snapshot) |
|---|---|---|---|---|---|
| 2026-12-25T02:19:12 | Full | Offsite Database Copy | BackupCopy | LAB-OFFSITE | **false** |
| 2026-12-25T02:06:18 | Increment | Production VM Backup | Backup | LAB-PRIMARY | true |
| 2026-12-23T02:07:12 | Increment | Production VM Backup | Backup | LAB-PRIMARY | true |
| 2026-12-22T02:08:24 | Full | Production VM Backup | Backup | LAB-PRIMARY | true |

**`vm-web`**

| Created (+01:00) | Type | Backup / Job | Job type | Repository | Repo online (snapshot) |
|---|---|---|---|---|---|
| 2026-12-25T02:09:40 | Full | Production VM Backup | Backup | LAB-PRIMARY | true |

`vm-web` has **no copy restore point at all** — `Offsite Database Copy` is configured to exclude it.

---

## 4. Current schedules and retention (configuration, not history)

Configuration is read from current job settings; it says nothing about whether past runs followed it.

| Job | Type | Workloads covered | Schedule | Retention | GFS | Repository |
|---|---|---|---|---|---|---|
| **Production VM Backup** (`…0001`) | Backup | `vm-db`, `vm-web`, `vm-batch` | Enabled, runs automatically, **daily at 02:00 local time, all 7 days** | **14 days** (time-based) | Disabled (weekly/monthly/yearly all off) | LAB-PRIMARY |
| **Offsite Database Copy** (`…0002`) | BackupCopy | Source job = Production VM Backup, **excluding `vm-web` and `vm-batch`** → `vm-db` only | Enabled, **Immediate / Continuous** | **7 restore points** | n/a | LAB-OFFSITE |

Both workloads therefore share one primary job, so the job's runtime state is not workload-specific: at snapshot time `Production VM Backup` showed status **Running**, `last_result: Failed`, `last_run 2026-12-25T18:35:10+01:00`, next run 2026-12-26T02:00:00+01:00. That "Running/Failed" is the job level. Per workload, `vm-db`'s latest completed attempt is the **failed** 06:01 run and its latest successful primary is 2026-12-25T02:01:04+01:00; `vm-web`'s latest (and only) attempt succeeded.

`vm-db` has two independent configured protections (primary + copy); `vm-web` has one.

---

## 5. 24-hour RPO comparison

**Definition used:** at reference time **R = 2026-12-26T02:08:00+01:00**, look at the **newest restore point whose repository was online in the snapshot**, and check whether its creation time falls at or after **2026-12-25T02:08:00+01:00** (i.e. age ≤ 24 h).

| Workload | Newest point on an online repo (+01:00) | Repository | Age at R | Within 24 h? |
|---|---|---|---|---|
| `vm-db` | 2026-12-25T02:06:18 (Increment) | LAB-PRIMARY | 25 h 01 m 42 s | **No**, 1 m 42 s over |
| `vm-web` | 2026-12-25T02:09:40 (Full) | LAB-PRIMARY | 23 h 58 m 20 s | Yes, 1 m 40 s to spare |

**Why `vm-db`'s newer point is not used:** point `…0004` (Full, 2026-12-25T02:19:12+01:00, `Offsite Database Copy`) is newer and would give an age of 23 h 48 m 48 s, but it sits on **LAB-OFFSITE, which was `online: false` in the snapshot**. Under the online-repository rule it does not count. Recorded on an offline repository, it is not a usable RPO point here and its recoverability is unproven.

**Also relevant to the RPO measurement:** the still-`Working` primary attempt starting 2026-12-25T18:36:03+01:00 had produced no restore point at the snapshot, so it does not improve the newest-point age despite being the most recent activity.

---

## 6. Repository states (from the snapshot, not re-queried)

| Repository | Type | Online | Capacity | Used | Free | Utilization |
|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | **true** | 2048.0 GB | 720.5 GB | 1327.5 GB | 35.18 % |
| LAB-OFFSITE | S3Compatible | **false** | 512.0 GB | 504.0 GB | 8.0 GB | 98.44 % |

- LAB-PRIMARY hosts all primary points for both workloads and was online. It is the only repository supporting the RPO numbers above.
- LAB-OFFSITE was offline and 98.44 % full, with 8.0 GB free. It hosts the only offsite copy point (`vm-db`, `…0004`). The copy job's last recorded run succeeded (2026-12-25T02:12:06+01:00, `next_run: null`), but repository availability is a separate fact from that run's result, and the repository was offline in the snapshot. I am not asserting why.

---

## 7. Limitations of this report

- Everything here reflects the connected server's snapshot taken at retrieval time; live state may differ, and no jobs were started or modified.
- `vm-db`'s one failure is reported with Veeam's exact task message, `Could not create VM snapshot`. That message describes what Veeam reported; it does not establish the underlying cause.
- The absence of attempt records between 2026-11-26 and 2026-12-22 is a property of what the history query returned, not proof that no such backups ran — and equally not proof that they did.
- Restore points, their `allowed_operations`, and an online repository are advertised capabilities only; this report does not verify recoverability, and `vm-web`'s single point is a single point of protection with no offsite copy.