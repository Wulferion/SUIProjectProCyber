**Short answer: `vm-batch` is covered by a backup policy, but there is currently no evidence it can be recovered** — the server shows no backup attempts and no recorded restore points for it.

## Policy coverage (configuration — yes)

`vm-batch` (VMware VM, `vm-1203`, in `vcenter.lab.example\LabDC\Production`) is a member of one confirmed job:

| Setting | Value |
|---|---|
| Job | **Production VM Backup** (Backup, enabled) |
| Schedule | Daily at 02:00 local time, every day |
| Retention | 14 days |
| GFS | Disabled |
| Repository | **LAB-PRIMARY** (online, 35% utilized, 1,327 GB free) |

Membership is based on current job configuration; the job's include list explicitly names `vm-batch` (40 GB), with no exclusions.

## Recoverability evidence (outcome — none found)

| Evidence checked | Result |
|---|---|
| Backup attempts for `vm-batch` | **None recorded** (empty history) |
| Recorded restore points | **None** |
| Latest successful primary backup / copy | None |
| Job-level state | Running now (session at 15%); **last result: Failed** (2026-12-25 18:35 +01:00), next run 2026-12-26 02:00 +01:00 |

## Interpretation

- Coverage on paper exists, but **recoverability does not**: with zero restore points and zero recorded attempts for this VM, nothing is available to restore today.
- The job's "Failed" last result is job-level and could reflect any VM in the job (it also includes `vm-db` and `vm-web`); Veeam does not attribute a cause here, and there are no per-VM task messages for `vm-batch` to inspect.
- The repository is online, but that alone does not establish anything about this VM's data — none is recorded on it.
- The job is currently running and scheduled to run again at 02:00 tomorrow; a successful future run would be the first point at which recovery evidence could exist.

If you want, I can check the other VMs in the job (`vm-db`, `vm-web`) to see whether the failure affected everything or just this workload's processing.