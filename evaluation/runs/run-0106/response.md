I'll start by listing repositories and jobs.


Now let me get the details behind those two jobs and the infrastructure summary.


Let me check the affected workloads — the copy job sources from the Production VM Backup job but excludes vm-web and vm-batch.


Let me confirm the other two workloads' repository exposure and get a reference time.


One more check to size the offsite copy set against its 7-point retention.


## Answer

**One repository is affected: `LAB-OFFSITE`** — it is *both* above 80% utilization **and** offline. `LAB-PRIMARY` is healthy on both counts. Only **8 GB** of free space remains on the affected repository.

Reference time for this report: **2026-12-28 18:15 +01:00** (Europe/Prague) / 17:15 UTC.

### Repository state

| Repository | Type | Capacity | Used | Free | Utilization | Online | Flagged? |
|---|---|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | 2048 GB | 720.5 GB | 1327.5 GB | 35.18% | Yes | No |
| **LAB-OFFSITE** | S3Compatible | 512 GB | 504 GB | **8 GB** | **98.44%** | **No** | **Yes — over 80% and offline** |

### Jobs that point at `LAB-OFFSITE`

| Job | Type | Enabled | State | Last result / run | Next run |
|---|---|---|---|---|---|
| Offsite Database Copy | BackupCopy | Yes | Stopped | Success — 2026-12-25 02:12:06 +01:00 | none scheduled (`next_run: null`; schedule is Immediate / Continuous) |
| Production VM Backup | VSphereBackup | Yes | **Running** | **Failed** — 2026-12-25 18:35:10 +01:00 | 2026-12-26 02:00:00 +01:00 |

- **Offsite Database Copy** is the job configured to write to `LAB-OFFSITE`. It is a *copy* job whose source is the **Production VM Backup** job, excluding `vm-web` and `vm-batch` — so its scope is **`vm-db` only**. Its job-level state is Stopped/Success, but that reflects the last run on 2026-12-25 02:12 +01:00, before the repository went offline.
- **Production VM Backup** writes to `LAB-PRIMARY`, not to the affected repository, so it is affected only indirectly: it is the source job feeding the copy job. Two config-vs-runtime notes: the job is still **enabled**, and its scheduled next run (2026-12-26 02:00 +01:00) is already earlier than the current reference time.

### Workloads affected

| Workload | In copy scope? | Offsite (copy) evidence | Primary (LAB-PRIMARY) evidence |
|---|---|---|---|
| **vm-db** | Yes — only workload copied to LAB-OFFSITE | Latest successful copy: attempt started 2026-12-25 02:12:26 +01:00, ended 02:20:17 +01:00 → restore point `50000000-…-0004`, type Full, created 2026-12-25 02:19:12 +01:00, repository LAB-OFFSITE, **`repository_online: false`**, 20 GiB transferred | Last success 2026-12-25 02:01:04–02:07:09 +01:00 → point `…-0003` (Increment). 3 points listed on LAB-PRIMARY (2026-12-22 Full, 2026-12-23 and 2026-12-25 Increments), all `repository_online: true` |
| vm-web | No — explicitly excluded | No copy recorded (`latest_successful_copy: null`) | Last success 2026-12-25 02:02:03–02:10:09 +01:00 → point `…-0005` |
| vm-batch | No — explicitly excluded | None | Configured in Production VM Backup, but **no attempt and no restore point is recorded** in the returned data |

**What this means for `vm-db`:** its most recent successful offsite copy is a single Full restore point on an offline, 98.44%-full repository. Veeam advertises restore operations (`StartEntireVmRestore`, `StartViVMInstantRecovery`, `StartFlrRestore`, etc.) on that point, but with the repository offline those operations are not confirmed to work. Its recoverable history in the data returned sits on LAB-PRIMARY.

### Two discrepancies worth checking (reported, not diagnosed)

1. The copy job's configuration keeps **7 restore points**, yet only **one** restore point is listed for `vm-db` on LAB-OFFSITE.
2. `vm-db` has an attempt on the **Production VM Backup** job still in state **Working**, started **2026-12-25 18:36:03 +01:00** with no end time — i.e. open for roughly three days as of the reference time. Its most recent *completed* primary attempt failed with Veeam's message **"Could not create VM snapshot"** (2026-12-25 06:01:04–06:04:06 +01:00, 0 bytes transferred). That message is what Veeam reported; the tools give no basis for attributing it to the repository.

### Tool note

One lookup failed: querying restore points by the copy backup object ID `20000000-0000-4000-8000-000000000002` returned **"No backup object found for '20000000-0000-4000-8000-000000000002'."** So the offsite point count above rests on the per-workload restore-point listing for `vm-db` via its workload name rather than on a backup-object lookup. An empty or failed result here is not proof the points do not exist elsewhere on the server.