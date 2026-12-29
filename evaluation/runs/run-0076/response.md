I'll start by gathering the environment snapshot: the known workloads, repository states, and current time reference.


Three workloads and two repositories found. Note `LAB-OFFSITE` (S3-compatible) is **offline**, so only `LAB-PRIMARY` counts toward "online repository". Now the restore points for each VM.


Let me add attempt-level context for the affected VMs to make the answer checkable.


Let me verify attempt history around the reference time, and confirm the job configuration, since one attempt for `vm-db` is still in progress.


## Answer

**All three known VMs miss a 24-hour RPO at the reference time.** Two have a newest point on an online repository that is just under 25 hours old; one has no restore point at all.

Reference time: **2026-12-26 03:00:00 +01:00**. Age = reference time − `creation_time` of the newest restore point that sits on a repository reported **online**. Data snapshot was actually collected later, at **2026-12-28 17:49:19 +01:00**; no restore point in the snapshot post-dates the reference time, so the comparison is clean.

### VMs with a point on an online repository — ranked oldest first

| # | VM | Newest point on online repo | Age at ref. time | Type | Job (kind) | Repository | Restore point ID |
|---|---|---|---|---|---|---|---|
| 1 | **vm-db** | 2026-12-25 02:06:18.865 +01:00 | **24 h 53 m 41 s** | Increment | Production VM Backup (primary) | LAB-PRIMARY — online | 50000000-0000-4000-8000-000000000003 |
| 2 | **vm-web** | 2026-12-25 02:09:40.794 +01:00 | **24 h 50 m 19 s** | Full | Production VM Backup (primary) | LAB-PRIMARY — online | 50000000-0000-4000-8000-000000000005 |

### VMs with no point on an online repository — listed separately

| VM | Status |
|---|---|
| **vm-batch** | **No restore points at all** — the restore-point lookup returned an empty result, and it has no backup attempt on record (`latest_attempt`, `latest_completed_attempt`, `latest_successful_primary_backup`, `latest_successful_copy` all null). No RPO coverage can be shown for it. |

### Why the other points don't count

- **vm-db** does have a *newer* point overall — a Full at **2026-12-25 02:19:12.164 +01:00** (24 h 40 m 48 s old) — but it is a **copy** produced by the *Offsite Database Copy* job onto **LAB-OFFSITE**, which is reported **offline**. So it cannot satisfy the online-repository criterion. It is also a copy, not a primary.
- **LAB-OFFSITE** (S3Compatible) is offline and 98.44% full (8 GB free of 512 GB). **LAB-PRIMARY** (WinLocal) is online at 35.18% used.
- vm-web and vm-batch have no successful copy at all (`latest_successful_copy` null).

### Attempt context (per-VM task outcomes, separate from the job-level state)

Job **Production VM Backup** (30000000-0000-4000-8000-000000000001) lists all three VMs, is enabled, scheduled daily at 02:00, 14-day retention, and its **job-level** state is `Running` / `last_result: Failed` / `last_run 2026-12-25 18:35:10.473 +01:00` / progress 15%. Job-level state can reflect other VMs in the same job, so the per-VM attempts are the relevant evidence:

- **vm-db** — latest completed attempt **Failed**, 2026-12-25 06:01:04 → 06:04:06 +01:00, Veeam's message: *"Could not create VM snapshot"*; `restore_point_id: null`, 0 bytes transferred. Its latest successful primary backup is the 02:01:04 → 02:07:09 attempt that produced the point at 02:06:18. There is also an attempt still **`Working`** (started 2026-12-25 18:36:03 +01:00, no end time, 0 bytes, no restore point) — an in-progress attempt does not count toward the RPO, and I note it is still listed as `Working` in a snapshot taken 2026-12-28.
- **vm-web** — only one attempt on record since 2026-12-24: **Success**, 2026-12-25 02:02:03 → 02:10:09 +01:00, producing the point at 02:09:40. No attempt is recorded for the later 18:35 job run.
- **vm-batch** — no attempts recorded in any window.

### Caveats

- Job `next_run` was **2026-12-26 02:00:00 +01:00**, i.e. one hour before the reference time. The snapshot contains no restore points dated 2026-12-26 or later for any of these VMs, so no point from that slot had been created by the reference time.
- I did not diagnose the snapshot failure; that is the message Veeam reported.
- The points above advertise restore operations (`StartEntireVmRestore`, instant recovery, FLR), but an advertised operation and an online repository do not prove a restore would succeed — no restore was tested.