I'll look up the workload and its policy and restore points.


Policy confirmed. Now checking whether it has actually produced restore points.


The job is currently running with a last result of "Failed". Let me check the attempt history and the job/repository details.


Restore points and attempt history are both empty. Let me establish the reference time for the job's last run.


## Short answer

**Coverage: yes.** `vm-batch` is an explicit include in an enabled, scheduled backup job.

**Recoverability: no evidence found.** The connected server reports **zero restore points** for `vm-batch`, and **zero backup or copy attempts** in its history. So the policy exists but has not (per this server's records) ever produced a recovery point for this VM.

---

## 1. Policy coverage (current configuration)

| Item | Value |
|---|---|
| Workload | `vm-batch` — VMware, inventory ID `vm-1203`, `vcenter.lab.example\LabDC\Production\vm-batch` |
| Job | `Production VM Backup` (id `30000000-…-0001`), type Backup, **enabled** |
| Membership | Listed in the job's `includes` (40 GB disk), alongside `vm-db` and `vm-web`; no exclusions apply to it |
| Unresolved selections | `unknown_membership_jobs: []` — no ambiguity |
| Schedule | Runs automatically, daily at 02:00 local, all 7 days |
| Retention | 14 days; GFS weekly/monthly/yearly all disabled |
| Destination | `LAB-PRIMARY` (WinLocal) |

## 2. Recoverability evidence

| Check | Result |
|---|---|
| Restore points (`get_workload_restore_points`) | **Empty list** — no recorded points, offline points included |
| Attempt history (`get_workload_backup_history`) | **Empty list** — no backup or copy attempts |
| `latest_attempt` / `latest_completed_attempt` | `null` |
| `latest_successful_primary_backup` / `latest_successful_copy` | `null` |

With 14-day retention and no restore points at all, there is nothing in a retention window to restore from. No copies exist either, so there is no secondary copy path.

## 3. Job-level runtime state — read with care

`Production VM Backup` reports: **status `Running`, `last_result: Failed`**, `last_run: 2026-12-25T18:35:10+01:00`, `next_run: 2026-12-26T02:00:00+01:00`, `progress_percent: 15`.

Two points to keep separate from the VM itself:
- This state is **job-level** and can reflect the other VMs in the job (`vm-db`, `vm-web`); it says nothing specific about `vm-batch` task outcomes — and the per-VM attempt list is empty.
- Compared to the reference time of **2026-12-28 20:16 +01:00** (Europe/Prague), `last_run` is ~3 days old and `next_run` has already passed, yet status still shows `Running` at 15%. I'm reporting that inconsistency as observed; the tools don't explain its cause. The job reported no task message for `vm-batch` beyond `last_result: Failed`.

## 4. Repository

`LAB-PRIMARY` is **online**, 2048 GB capacity, 1327.5 GB free (35.18% used). That confirms the destination is reachable and has room — it does **not** demonstrate that a restore would succeed, since there is no point to restore.

## Caveats

- The empty restore-point and attempt lists are empty results returned by this server: no matching backup object records were found *on the connected server*. That is not proof of absence elsewhere, and since nothing errored, I have no Veeam error text to quote for these lookups.
- I did not attempt any restore or verification, and no "verify" result exists in the data returned — so I can't speak to recoverability beyond the absence of restore points.