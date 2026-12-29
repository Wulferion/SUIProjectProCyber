I'll start by checking repository status and job configuration.


Two repositories exist, and both jobs are relevant. Let me get job detail and infra health, plus find the workloads.


Now let me check the workload-level picture for the VMs involved, particularly the copy job's scope.


Now the other two VMs in the primary job scope.


## Answer

One repository is over the threshold, and it is also offline: **LAB-OFFSITE** (S3-compatible) — 98.44% used, with **8.0 GB free**. LAB-PRIMARY is healthy (35.18%, 1,327.5 GB free).

### Repository state

| Repository | Type | Used / Capacity | Free | Utilization | Online |
|---|---|---|---|---|---|
| **LAB-OFFSITE** | S3Compatible | 504.0 / 512.0 GB | **8.0 GB** | **98.44%** | **No** |
| LAB-PRIMARY | WinLocal | 720.5 / 2,048.0 GB | 1,327.5 GB | 35.18% | Yes |

LAB-OFFSITE meets both conditions in your question. Its `out_of_date` field is null, so the server does not flag the figures as stale — but because the repository is offline, treat 504 GB used / 8 GB free as the last reported values rather than a live measurement.

### Jobs tied to LAB-OFFSITE

| Job | Type | Enabled | Status / last result | Last run | Configured repository |
|---|---|---|---|---|---|
| **Offsite Database Copy** | BackupCopy | Yes | Stopped / Success | 2026-12-25T02:12:06+01:00 | LAB-OFFSITE |

Configuration: schedule `Immediate` / `Continuous`, retention 7 restore points, source = job *Production VM Backup* with **vm-web and vm-batch explicitly excluded**. So its effective content is **vm-db only**, which the restore-point data confirms. `next_run` is null and the job is Stopped despite `enabled: true` and a Continuous schedule — I'm reporting that combination as-is; the tools don't explain it.

Production VM Backup itself targets LAB-PRIMARY (online, plenty of free space), so the primary job is not space-constrained by these repositories.

### Workloads affected or at risk

| Workload | In copy job? | Last successful primary | Last successful copy | Offsite points |
|---|---|---|---|---|
| **vm-db** | Yes | 2026-12-25T02:06:18+01:00 (Increment, on LAB-PRIMARY) | 2026-12-25T02:19:12+01:00 (Full, on **LAB-OFFSITE**) | 1, on an **offline** repository |
| vm-web | No (excluded) | 2026-12-25T02:09:40+01:00 (Full, LAB-PRIMARY) | none | none |
| vm-batch | No (excluded) | none | none | none |

**vm-db** is the only workload whose offsite protection depends on LAB-OFFSITE. Its sole copy restore point (`50000000-0000-4000-8000-000000000004`) is listed with `repository_online: false` and malware status Clean. The point advertises `StartEntireVmRestore`, instant recovery and FLR operations, but since its repository is offline, those advertised operations are not evidence that a restore would succeed today.

Two further observations on vm-db's offsite coverage: the copy job is configured to keep 7 restore points, and only one copy point is recorded, so the remaining offsite retention is far thinner than configured; and the VM was backed up to LAB-PRIMARY on Dec 22, 23 and 25, but only the Dec 25 point appears in offsite restore points.

### Free space and headroom

- **LAB-OFFSITE: 8.0 GB free.** For scale, the vm-db copy attempt on Dec 25 recorded 21,474,836,480 bytes transferred (≈20 GiB). That is transferred data, not a measured repository footprint, but it is well above the 8 GB remaining, so there is little or no room for another copy of this VM at the observed transfer volume.
- **LAB-PRIMARY: 1,327.5 GB free**, not a current constraint.

### Adjacent findings (not caused by repository capacity)

- **Production VM Backup** (job `30000000-...-001`, daily 02:00, 14-day retention) shows status Running, last_result **Failed**, last run 2026-12-25T18:35:10+01:00, progress 15%. Workload-level: vm-db has an in-progress attempt started 2026-12-25T18:36:03+01:00 (state Working, no result yet) and a prior completed attempt that **Failed at 2026-12-25T06:04:06+01:00 with the message "Could not create VM snapshot"**. That message points at snapshot creation, not repository space, and the job writes to LAB-PRIMARY which is online with ample free space. I'm not attributing a root cause beyond the message Veeam reported.
- Those timestamps are Dec 25, while the current reference time is **2026-12-28T18:22+01:00** (Europe/Prague). The snapshot shows no job activity between Dec 25 and now — worth confirming separately if you expected daily runs.
- **vm-batch** is included in the Production VM Backup configuration but the tools return no attempts, no restore points and no configured copy for it. That is outside the repository question, but it means vm-batch currently has no recoverable point recorded on this server.

### Caveats

- Utilization percentages, free space and online state come from the repository listing; for the offline repository they are last-known values.
- Repository capacity alone doesn't determine copy success — the copy job's own last result was Success at 2026-12-25T02:12:06+01:00, before the current space and offline readings.
- No restore points were found for vm-batch on the connected server; an empty successful lookup means no matching backup object was found here, not proof of absence elsewhere.