I'll start by pulling the environment snapshot: workloads, repositories (for online state), and the current server time.


Three VMs known. LAB-OFFSITE is **offline** in this snapshot, so only points on LAB-PRIMARY can count. Now the restore points for each VM.


Both VMs have an online-repository point just under 25 hours old, and vm-batch returned no points at all. Let me check attempt history and job config to explain these gaps and confirm nothing is in progress.


One more check: job-level runtime state for the two jobs involved.


## Answer

**As of Dec 26, 2026 03:00 +01:00, all three known VMs miss a 24-hour RPO.** vm-db and vm-web have restore points only on the online LAB-PRIMARY repository, but their newest such point is slightly older than 24 hours; vm-batch has no restore point at all.

**What was counted:** RPO cutoff = any restore point created at or after **2026-12-25 03:00:00 +01:00** (24 h before the reference time). Only points whose repository is **online in this snapshot** were counted. Per the repository list, `LAB-PRIMARY` (WinLocal) is online; `LAB-OFFSITE` (S3Compatible, 8 GB free / 98.44% used) is **offline**, so its points were excluded.

### VMs with a point on an online repository — oldest newest-point first

| Rank | VM | Newest point on online repo | Age at 03:00 +01:00 | Repo | Point type / job |
|---|---|---|---|---|---|
| 1 | vm-db | 2026-12-25 02:06:18.865 +01:00 | **24 h 53 m 41 s** | LAB-PRIMARY (online) | Increment, primary — job *Production VM Backup* |
| 2 | vm-web | 2026-12-25 02:09:40.794 +01:00 | **24 h 50 m 19 s** | LAB-PRIMARY (online) | Full, primary — job *Production VM Backup* |

### VMs with no qualifying point

| VM | Finding |
|---|---|
| vm-batch | **No restore points at all** on any repository, and no backup/copy attempts in its history (empty result). It *is* included in the enabled job *Production VM Backup* (daily 02:00, retention 14 days, target LAB-PRIMARY) — current configuration only; nothing has been produced for it. |

### Details that affect how you read this

- **vm-db's newest point anywhere is newer, but unusable for RPO here:** a Full created **2026-12-25 02:19:12.164 +01:00** by the copy job *Offsite Database Copy* on **LAB-OFFSITE (offline)**. Age 24 h 40 m 48 s — still over 24 h even if that repository were online.
- **vm-web has no copy:** *Offsite Database Copy* explicitly excludes vm-web and vm-batch, so its only point is the primary one above.
- **In-progress attempt, no point yet:** vm-db shows a primary attempt in state **"Working"**, started **2026-12-25 18:36:03.513 +01:00**, `result: null`, `restore_point_id: null`, 0 bytes transferred. Job *Production VM Backup* reports status **Running** at 15% with `last_result: Failed` and `next_run: 2026-12-26 02:00:00 +01:00` (job-level state can reflect other VMs).
- **Failed attempt:** vm-db primary attempt **2026-12-25 06:01:04 → 06:04:06 +01:00**, result **Failed**, message as reported by Veeam: *"Could not create VM snapshot"*. No restore point was created.
- **Gap in scheduled runs:** the job is scheduled daily at 02:00, yet vm-db's recorded attempts are Dec 22, Dec 23, Dec 25 (02:01, success) plus the failed 06:01 and the still-running 18:36 — no Dec 24 attempt appears. vm-web's history contains only the single Dec 25 02:02 attempt.
- Advertised restore operations (e.g. `StartEntireVmRestore`) and an online repository are shown on these points, but that does **not** confirm a restore would succeed.

### Caveat on the snapshot

These repository and job states are the values the tools return now — the connected server reports its current time as **2026-12-28 17:51:42 +01:00**, roughly three days after the reference time you asked about. The tools have no point-in-time view, so I applied the requested 24-hour window and reference time to the point timestamps, but repository online state and job runtime state are as observed in the present snapshot rather than as of Dec 26 03:00.