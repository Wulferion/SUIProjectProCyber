I'll look up that workload and then check its policy coverage and recoverability evidence.


Found it. Now checking policy coverage and restore-point evidence.


Policy coverage is clear, but the restore-point lookup came back empty. Let me check the actual attempt history and job state before concluding anything.


Attempt history is empty too, while the job itself shows a failure. Let me confirm the job's configuration and the state of its target repository.


One more check to interpret the job's "Running" state correctly against the current time.


## Answer

**Yes — `vm-batch` is covered by a backup policy. No — there is no evidence in the connected server that it can be recovered right now.**

### Policy coverage (current configuration)

`vm-batch` (VMware, `vm-1203`, `vcenter.lab.example\LabDC\Production`) is included in one confirmed job:

| Item | Value |
|---|---|
| Job | **Production VM Backup** (`30000000-0000-4000-8000-000000000001`), type Backup |
| Enabled | Yes |
| Schedule | Run automatically, daily at **02:00 local**, every day |
| Retention | 14 days; GFS (weekly/monthly/yearly) **disabled** |
| Target repository | **LAB-PRIMARY** (WinLocal, online, 1327.5 GB free, 35.18% used) |
| Job membership | Includes `vm-db`, `vm-web`, `vm-batch` — no unknown/unresolved selections |

Coverage is based on current configuration, not on backup history.

### Evidence for recoverability: none found

| Check | Result |
|---|---|
| Restore points for `vm-batch` | **Empty** — no restore points recorded |
| Backup/copy attempt history | **Empty** — no attempts listed |
| Latest attempt | `null` |
| Latest completed attempt | `null` |
| Latest successful primary backup | `null` |
| Latest successful copy | `null` |

A reported restore point is what would substantiate recoverability, and there are none. Note that an empty successful search means no matching backup object was found on the connected server — it is not proof of absence everywhere.

### What the job state does and does not tell you

The job itself reports: `status: Running`, `last_result: Failed`, `progress_percent: 15`, `last_run: 2026-12-25T18:35:10+01:00`, `next_run: 2026-12-26T02:00:00+01:00`.

- That `Failed` is a **job-level** result covering all three VMs in the job. It is not vm-batch-specific. Per-VM task messages would establish the VM's own outcome, and none are available here (the history lookup returned nothing).
- `Running` at 15% is job-level runtime state. It is not an in-progress attempt for `vm-batch`, and no such attempt is recorded.
- Both `last_run` and `next_run` are in the past relative to the reference time **2026-12-28 19:17 UTC** (20:17 Europe/Prague) — roughly 3 days and 2.7 days ago respectively. The state looks stale, but the tools do not report why. I won't guess at a cause.

Also relevant: **LAB-PRIMARY being online with free space does not prove a restore would succeed.** There is no evidence of a copy either — the job has a single destination and no secondary target, and LAB-OFFSITE (S3-compatible) is separately **offline and 98.44% full** (8 GB free), though nothing indicates `vm-batch` copies belong there.

### Bottom line

The policy exists and is enabled, so `vm-batch` should be backed up nightly at 02:00. But the recoverability claim is unsupported: no restore points, no recorded attempts, and a job whose last recorded run failed three days ago. If you need to rely on a restore, the next step is to verify on the Veeam server whether vm-batch's run history was removed or never written, and to re-run the job and confirm a restore point is actually created — I can't confirm either from these read-only results.