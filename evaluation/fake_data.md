# Fake Veeam data: evaluation reference

This is the answer key for the synthetic snapshot in [`fake_veeam/fixtures.json`](../fake_veeam/fixtures.json). It describes what the fixture records, not a live Veeam server. The lab has three VMware VMs, a nightly production backup job, and an offsite copy job that copies only the database VM.

## How the records connect

- **Workload → restore points:** `restorePointsByObject` is keyed by the backup object's UUID (`backupObjects[].id`), not its VMware inventory ID (`objectId`, such as `vm-1201`). Each restore point's `backupId` identifies the backup it belongs to.
- **Restore point → backup → job and repository:** `backups[].jobId` and `repositoryId` identify the job and storage behind a point. A job and its backup can share a name but have different IDs. In both backups, `policyUniqueId` equals `jobId`.
- **Job → configuration, state, and runs:** `jobs` describes configured membership, schedule, and retention. `jobStates` is a status snapshot keyed by the same job ID. `sessions` contains individual runs and a scan; each has a `jobId`.
- **Run → per-VM tasks:** `taskSessions[].sessionId` points to the parent run. Multiple VMs can have tasks in the same run. A backup task's `restorePointId`, when present, identifies the point it produced. The antivirus task references an existing point instead. A point's own `sessionId` still identifies the backup or copy run that produced it.

Tables use short IDs for readability. For example, `P3` is `50000000-0000-4000-8000-000000000003`. Each family uses the first UUID segment below, the middle `-0000-4000-8000-`, and the numeric suffix padded to 12 digits.

| Short ID | Record | First UUID segment |
|---|---|---|
| `O` | Backup object | `10000000` |
| `B` | Backup | `20000000` |
| `J` | Job or job state | `30000000` |
| `R` | Repository | `40000000` |
| `P` | Restore point | `50000000` |
| `F` | Backup file reference | `60000000` |
| `S` | Parent session | `70000000` |
| `T` | Task session | `80000000` |

## Workloads and configured protection

All three are VMware virtual machines under `vcenter.lab.example\LabDC\Production\<VM name>`. The sizes below come from the production job's VM selection, not the backup-object rows.

| VM | Backup object | VMware `objectId` | Configured size | Production job (`J1`) | Offsite copy (`J2`) | Recorded restore points |
|---|---|---|---|---|---|---|
| `vm-db` | `O1` | `vm-1201` | 100 GB | Included | Included through the source job | 4: 3 primary, 1 offsite |
| `vm-web` | `O2` | `vm-1202` | 20 GB | Included | Explicitly excluded | 1 primary |
| `vm-batch` | `O3` | `vm-1203` | 40 GB | Included | Explicitly excluded | 0 |

The raw `backupObjects` list has **four rows but three distinct workloads**. In order, the rows are `vm-db` (count 3), `vm-web` (1), `vm-batch` (0), and `vm-db` again (1). Both database rows have the same UUID and inventory ID. Neither row has a `backupId`; the 3-primary/1-offsite split comes from the actual restore points. `vm-batch` has no entry in `restorePointsByObject` and no task history in the fixture. It is still configured in the primary job; the data does not say why it has no points.

## Jobs, backups, and repositories

| Job | Configuration | Backup and destination |
|---|---|---|
| `J1` — **Production VM Backup** | Enabled, high priority. Runs automatically every day at 02:00 local time. Incremental backup mode, auto-selected proxies, 14-day retention, GFS (weekly/monthly/yearly retention) disabled. No explicit VM or disk exclusions; template exclusion is enabled, including for incrementals. | `B1`, also named **Production VM Backup**, created `2026-12-22T02:00:04.243987` → `R1` **LAB-PRIMARY**. |
| `J2` — **Offsite Database Copy** | Enabled. Sources `J1` but excludes `vm-web` and `vm-batch`, leaving only `vm-db`. Immediate mode, continuous schedule, retention of 7 restore points, GFS disabled, transaction-log copy disabled. | `B2`, also named **Offsite Database Copy**, created `2026-12-25T02:12:06.128430` → `R2` **LAB-OFFSITE**. |

The two backup creation timestamps above have no timezone offset in the JSON. Restore points, session times, and job-state run timestamps use `+01:00`. The production job's configuration type is `Backup`, while its state and its reference as a source job use `VSphereBackup`.

| Repository | Type and location | Capacity | Used | Free | State |
|---|---|---:|---:|---:|---|
| `R1` — **LAB-PRIMARY** | `WinLocal`, directly attached to `veeam.lab.example`, `E:\LabBackups` | 2048 GB | 720.5 GB | 1327.5 GB | Online |
| `R2` — **LAB-OFFSITE** | `S3Compatible`, host field `Direct`, `amazonS3://s3.lab.example/offsite/veeam` | 512 GB | 504 GB | 8 GB | Offline |

`LAB-OFFSITE` is about 98.4% used (calculated from the fixture). Its offline status and low free space are separate observations: neither is given as the cause of the other or of a job failure. `LAB-PRIMARY` also has a `hostId` (`40000000-0000-4000-8000-000000000003`), but there is no separate host record in the fixture.

### Job-state snapshot

| Job | Current status and linked session | `lastResult` | `lastRun` | `nextRun` | Workload count |
|---|---|---|---|---|---:|
| Production VM Backup | `Running`, 15%, `S6` (`Working`) | `Failed` | `2026-12-25T18:35:10.473201+01:00` | `2026-12-26T02:00:00+01:00` | 3 |
| Offsite Database Copy | `Stopped`, 100%, `S4` | `Success` | `2026-12-25T02:12:06.128430+01:00` | Not supplied | 1 |

The primary job's `lastRun` matches the start of the **current** run (`S6`), not the start of the failed earlier run (`S5`). `S6` has no result or end time yet. Its job-state progress shows 7 minutes elapsed, no defined bottleneck, a rate of `N/A`, and zero processed/read/transferred bytes. The offsite state shows 8 minutes 12 seconds, a `Target` bottleneck, and `41.6 MB/s`. Its historical success does not make the destination currently online. `Stopped` is a run status, not a disabled configuration.

## Restore points

These are all five points, sorted by creation time for comparison. All are VMware points with `malwareStatus: Clean`.

| Point | VM | Type | Created (`+01:00`) | Backup / repository | Producing run / task | File reference |
|---|---|---|---|---|---|---|
| `P4` | `vm-db` | `Full` | `2026-12-25T02:19:12.164321+01:00` | `B2` / LAB-OFFSITE | `S4` / `T5` | `F4` |
| `P5` | `vm-web` | `Full` | `2026-12-25T02:09:40.794018+01:00` | `B1` / LAB-PRIMARY | `S3` / `T4` | `F5` |
| `P3` | `vm-db` | `Increment` | `2026-12-25T02:06:18.865441+01:00` | `B1` / LAB-PRIMARY | `S3` / `T3` | `F3` |
| `P2` | `vm-db` | `Increment` | `2026-12-23T02:07:12.412650+01:00` | `B1` / LAB-PRIMARY | `S2` / `T2` | `F2` |
| `P1` | `vm-db` | `Full` | `2026-12-22T02:08:24.502170+01:00` | `B1` / LAB-PRIMARY | `S1` / `T1` | `F1` |

`B1` has four points across two VMs, not four points for `vm-db`. `B2` has one point, for `vm-db` only. The newest database point overall is `P4` on the offline repository; the newest database point on an online repository is `P3`. These are recorded points, not proof of a successful restore. The fixture links the copy job to its source job, but does not identify a source restore point for `P4` or encode incremental-chain dependencies.

Every point lists the same `allowedOperations`: `StartEntireVmRestore`, `StartFCDInstantRecovery`, `StartViVMInstantRecovery`, and `StartFlrRestore`. These are metadata, not operations implemented by the fake server. `backupFileId` is a reference only; the fixture contains no backup-file records.

## Run and task history

Times in these tables are local (`+01:00`) to the second; the JSON retains fractional seconds. Sessions are sorted by start time here, not by their IDs or storage order.

| Run | Job and session type | Date | Start → end | State / result | Tasks |
|---|---|---|---|---|---|
| `S6` | `J1`, `BackupJob` | 2026-12-25 | 18:35:10 → — | `Working`, 15%, no result yet | `T7` `vm-db` incremental in progress; no point |
| `S5` | `J1`, `BackupJob` | 2026-12-25 | 06:00:08 → 06:04:12 | `Stopped` / `Failed`: “Could not create VM snapshot” | `T6` `vm-db` incremental failed; no point |
| `S7` | `J1`, `MalwareDetection` | 2026-12-25 | 03:00:08 → 03:05:09 | `Stopped` / `Success` | `T8` antivirus scan of `vm-db` point `P3`: `Finished` / `Clean` |
| `S4` | `J2`, `BackupCopyJob` | 2026-12-25 | 02:12:06 → 02:20:18 | `Stopped` / `Success` | `T5` `vm-db` full offsite copy → `P4` |
| `S3` | `J1`, `BackupJob` | 2026-12-25 | 02:00:06 → 02:10:15 | `Stopped` / `Success` | `T3` `vm-db` increment → `P3`; `T4` `vm-web` full → `P5` |
| `S2` | `J1`, `BackupJob` | 2026-12-23 | 02:00:07 → 02:08:12 | `Stopped` / `Success` | `T2` `vm-db` increment → `P2` |
| `S1` | `J1`, `BackupJob` | 2026-12-22 | 02:00:04 → 02:09:11 | `Stopped` / `Success` | `T1` `vm-db` full → `P1` |

All seven backup/copy tasks have `type: Backup`; `T8` has `type: Antivirus`. Completed backup/copy tasks are `Stopped` even when successful. `T7` is `Working` with no result or end time. The failed run and failed task both report the same snapshot error and were not canceled. The scan is not a backup attempt: the scan run succeeded, its scan result was `Clean`, and it did not create a new point. `P3` is the only point with an explicit scan task; the others merely carry a `Clean` status in the fixture.

| Task | Date | Start → end | Bottleneck | Duration | Processing rate as stored | Processed / read / transferred (GiB) |
|---|---|---|---|---|---|---|
| `T7` | 2026-12-25 | 18:36:03 → — | `NotDefined` | 00:06:07 | `N/A` | 0 / 0 / 0 |
| `T6` | 2026-12-25 | 06:01:04 → 06:04:06 | `NotDefined` | 00:03:02 | `N/A` | 0 / 0 / 0 |
| `T8` | 2026-12-25 | 03:01:04 → 03:05:06 | — | — | — | — |
| `T5` | 2026-12-25 | 02:12:26 → 02:20:17 | `Target` | 00:07:51 | `43.5 MB` | 100 / 30 / 20 |
| `T4` | 2026-12-25 | 02:02:03 → 02:10:09 | `Source` | 00:08:06 | `42.1 MB` | 20 / 10 / 4 |
| `T3` | 2026-12-25 | 02:01:04 → 02:07:09 | `Source` | 00:06:05 | `28.1 MB` | 100 / 10 / 2 |
| `T2` | 2026-12-23 | 02:01:04 → 02:08:10 | `Source` | 00:07:06 | `36.1 MB` | 100 / 15 / 3 |
| `T1` | 2026-12-22 | 02:01:04 → 02:09:07 | `Source` | 00:08:02 | `212.4 MB` | 100 / 100 / 20 |

The task size columns convert the fixture's byte counts to GiB; rate strings are quoted as stored, without adding `/s` to the task values. The configured daily schedule does not imply a logged run for every day: there is no December 24 session in this snapshot.

## Checks for evaluating answers

| Question | Expected answer |
|---|---|
| How many workloads are known? | Three distinct VMs in four backup-object rows. The fourth row repeats `vm-db`. |
| When was `vm-db` last successfully backed up? | Distinguish the primary backup (`P3`, Dec 25 at 02:06:18, under successful run `S3`) from the later offsite copy (`P4`, 02:19:12, under successful run `S4`). These are point creation times; run completion times are listed separately. |
| What is the latest `vm-db` backup attempt? | `T7` in `S6` is still working. The latest completed backup attempt was `T6` in `S5`, which failed to create a VM snapshot. Neither attempt produced a point. |
| What is the newest `vm-db` recovery option on an online repository? | `P3`, an incremental point on LAB-PRIMARY. The newer `P4` is listed on offline LAB-OFFSITE; the fixture does not establish that it is currently usable. |
| Is `vm-batch` backed up? | It is configured in the primary job, but no restore point or backup task is recorded for it. It is excluded from the offsite copy. Do not infer a failure or a reason for the missing history. |
| Was the latest database point scanned? | The only explicit antivirus scan was of primary point `P3`, with result `Clean`. The newer offsite `P4` is marked `Clean` but has no scan task in the fixture. |
| Are the policies being met? | The configured policies are 14 days for primary and 7 points for offsite. The recorded history is not enough to conclude that retention has been satisfied or violated. |

### Fake API details that affect counts

In [`fake_veeam/app.py`](../fake_veeam/app.py), list routes default to three rows per page and preserve fixture order. The first page of `/api/v1/backupObjects` misses the second `vm-db` row, and the first page of `/api/v1/backupObjects/{id}/restorePoints` for `O1` misses `P1`. The unfiltered `/api/v1/restorePoints` returns the database points before the web point, not a globally time-sorted list. Its `backupIdFilter` gives four points for `B1` and one for `B2` across all pages. An object-scoped point query for `O3` returns an empty list; an unknown object UUID returns 404.

`/api/v1/taskSessions` matches `nameFilter` case-sensitively (exact, or using leading/trailing `*`). `nameFilter=vm-db` alone returns seven tasks across all pages, including the scan. Adding `typeFilter=Backup` returns six, including the offsite copy, failure, and in-progress attempt. To distinguish primary backup from offsite copy, use `sessionType` or resolve `sessionId` to the parent run and its `jobId`. Date bounds apply to task creation time, require an offset, and are exclusive at both ends.
