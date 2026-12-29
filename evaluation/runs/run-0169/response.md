I'll look up that workload first.


Found `vm-batch` (VMware, UUID `10000000-0000-4000-8000-000000000003`). Now checking policy, restore points, and backup history.


The policy is confirmed, but restore points came back empty and no attempts are recorded for this VM, while the parent job reports "Running/Failed". Let me dig into the job state, attempt history, and the target repository.


Attempt history and restore points are both empty for `vm-batch`. Let me re-query by exact name to rule out a UUID lookup issue, and check the sibling VMs in the same job plus overall job/repository health.


Confirmed: sibling VMs in the same job have restore points, but `vm-batch` has none. Let me check the copy job landscape and get a reference time.


## Answer

**`vm-batch` is in the backup policy's configuration, but there is no evidence it can be recovered.** It has zero recorded restore points and zero recorded task attempts, so nothing on the connected server shows a recoverable copy of it.

---

### 1. Policy coverage — yes (configuration only)

`vm-batch` resolves to `vcenter.lab.example\LabDC\Production\vm-batch`, UUID `10000000-0000-4000-8000-000000000003`, objectId `vm-1203`, 40 GB, VMware.

| Job | Type | Enabled | Schedule | Retention | Repository |
|---|---|---|---|---|---|
| Production VM Backup (`30000000-...0001`) | Backup | Yes | Daily 02:00, all 7 days | 14 days | LAB-PRIMARY |
| Offsite Database Copy (`30000000-...0002`) | BackupCopy | — | Stopped (last run Success) | — | LAB-OFFSITE |

- `vm-batch` is an explicit include of **Production VM Backup** (alongside `vm-db` and `vm-web`).
- Excludes list is empty for VMs and disks; only templates are excluded from incremental. `unknown_membership_jobs` was empty, so membership is resolved, not ambiguous.
- **No copy job covers it.** The only `BackupCopy` job's restore points belong solely to `vm-db`, so `vm-batch` has no offsite/secondary protection.

### 2. Recoverability evidence — none present

| Check | Result for `vm-batch` |
|---|---|
| Restore points (by UUID and by name) | **Empty** for both |
| Backup/copy attempts (by UUID and by name) | **Empty** |
| Latest attempt / latest completed / latest successful primary / latest successful copy | all `null` |
| Backup policy `unknown_membership_jobs` | empty |

This is not a lookup or tool failure: the same calls returned data for the sibling VMs, which shows the absence is specific to `vm-batch`.

### 3. Context: the parent job is itself in a bad state

Job-level state for **Production VM Backup** (`30000000-...0001`) — this reflects the job as a whole, not `vm-batch` specifically:

- Status **Running**, `last_result` **Failed**, `progress_percent` **15%**
- `last_run` `2026-12-25T18:35:10+01:00`, `next_run` `2026-12-26T02:00:00+01:00`
- Reference time now: `2026-12-28T20:16+01:00`

So the recorded job state has shown "Running at 15%" since 25 Dec, with a recorded result of Failed, while the next scheduled run (26 Dec 02:00) is itself already in the past relative to the reference time. I'm reporting those fields as recorded; the tools do not establish why.

Sibling evidence (same job, `LAB-PRIMARY`, all `malware_status` Clean, `repository_online` true, offered operations include `StartEntireVmRestore` and `StartViVMInstantRecovery`):

| VM | Restore points |
|---|---|
| `vm-db` | 3 (Full `2026-12-22T02:08:24+01:00`, Increment `2026-12-23T02:07:12+01:00`, Increment `2026-12-25T02:06:18+01:00`) + 1 copy Full `2026-12-25T02:19:12+01:00` |
| `vm-web` | 1 (Full `2026-12-25T02:09:40+01:00`) |
| `vm-batch` | **none** |

### 4. Repository availability (does not change the answer)

| Repository | Type | Online | Capacity / Used | Utilization |
|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | Yes | 2048 GB / 720.5 GB | 35.18% |
| LAB-OFFSITE | S3Compatible | **No** | 512 GB / 504 GB | 98.44% |

`LAB-PRIMARY` is online with free space, so repository availability is not what's blocking `vm-batch`. `LAB-OFFSITE` is offline, but that is moot for this question since `vm-batch` has no points there — and the `vm-db` copy point stored there would not be usable while it is offline. An advertised restore operation and an online repository do not by themselves prove a restore will succeed, and here there isn't even a point to attempt a restore from.

---

### Bottom line and limitation

- **Covered by policy:** yes — configured member of Production VM Backup, daily 02:00, 14-day retention, targeting LAB-PRIMARY. That is intent, not proof of protection.
- **Evidence of recoverability:** none. No restore points, no task attempts, no successful primary backup, no copy.
- **Stated limitation:** an empty successful result means no matching backup object was found on this connected server; it is not proof of absence everywhere. If `vm-batch` was recently added to the job, or its backups were removed/pruned, that would be consistent with what's shown, but I can't confirm either from these tools. To establish that, the job's session logs for `70000000-...0006` (session_id on the Running job state) would be the next place to look.