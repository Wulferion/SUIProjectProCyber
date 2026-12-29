I'll look up the workload first.


Found it — one match. Now let me check policy coverage, restore points, and status in parallel.


Policy coverage is clear, but there are no restore points and no recorded attempts. Let me check the backup history and the job/repository state to understand that gap.


Let me get the reference time so I can frame the timing accurately.


## Short answer

**Yes — `vm-batch` is covered by a backup policy, but there is currently no evidence that it can be recovered.** It is a confirmed member of an enabled daily job, yet the server has **no restore points and no recorded backup attempts** for it. Policy membership proves configuration only; it is not recoverability.

## Policy coverage (current configuration)

| Field | Value |
|---|---|
| Workload | `vm-batch` — VMware, inventory id `vm-1203` |
| Path | `vcenter.lab.example\LabDC\Production\vm-batch` |
| Job | `Production VM Backup` (`30000000-0000-4000-8000-000000000001`, type Backup) |
| Job enabled | Yes |
| Schedule | Daily, every day, 02:00 local |
| Retention | 14 days (GFS weekly/monthly/yearly all disabled) |
| Repository | `LAB-PRIMARY` (`40000000-0000-4000-8000-000000000001`) |
| Unresolved membership jobs | None |

The job's explicit include list contains three VMs — `vm-db` (100 GB), `vm-web` (20 GB) and `vm-batch` (40 GB) — with no VM or disk exclusions (only templates excluded from incremental), so membership is a direct include, not an inference.

## Recovery evidence (the gap)

| Check | Result |
|---|---|
| Restore points | **None** (empty result) |
| Backup/copy attempts | **None** (empty result) |
| Latest attempt (any) | None |
| Latest completed attempt | None |
| Latest successful primary backup | None |
| Latest successful copy | None |

So there is no restore point to restore from, and no completed attempt to evaluate. The empty restore-point and history results are successful lookups that returned nothing for this workload on the connected server — that means no matching records here, not proof that no backup exists anywhere (for example under a different name or on a system this server doesn't track).

Additional points on separation of concerns:

- **Nothing shows vm-batch being backed up as a copy.** No successful copy is recorded, and the job is type Backup, not a copy job.
- **Repository state is not recovery evidence.** `LAB-PRIMARY` is online (WinLocal, 2048 GB capacity, 720.5 GB used / 1327.5 GB free, 35.18% utilization). An online repository with free space says nothing about whether a restorable point exists — and here none does.
- **The job-level state is the job's, not the VM's.** The job reports `Running`, last result `Failed`, progress 15%. That reflects the job as a whole, which also contains `vm-db` and `vm-web`, so it cannot be attributed to `vm-batch` specifically. No task message for `vm-batch` itself is available.

## One timing discrepancy worth flagging

Reference time is **2026-12-28T20:15 +01:00** (Europe/Prague). The job state reports last run **2026-12-25T18:35:10.473201 +01:00** as still `Running` at 15%, with a next run of **2026-12-26T02:00 +01:00** — a next run that is now already in the past. That reported state appears stale relative to the reference time, and I can't resolve it from the data available.

## Suggested next step

Since the tool results show the job enabled with a healthy repository but no attempts at all for this VM, the two things worth checking in the Veeam console are the job session from 2026-12-25 (currently reported as failed/incomplete) and whether `vm-batch` has ever produced a restore point since being added. Until a successful attempt and a restore point exist, I'd treat `vm-batch` as **protected by policy but not currently recoverable**. I can also look at `vm-db` or `vm-web` if you want to see whether the same job succeeded for the other members.