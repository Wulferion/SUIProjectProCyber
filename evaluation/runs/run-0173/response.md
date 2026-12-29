**Yes—`vm-batch` is covered by a configured backup policy. However, there is currently no recorded restore point or successful backup attempt demonstrating that it can be recovered.**

### Policy coverage

`vm-batch` (VMware object `vm-1203`) is explicitly included in the **Production VM Backup** job:

| Setting | Value |
|---|---|
| Job type / state | Primary backup; enabled |
| Schedule | Automatically every day at **02:00 local time** |
| Retention | **14 days** |
| Repository | **LAB-PRIMARY** |
| GFS retention | Disabled |

### Recovery evidence and gaps

- **No restore points are recorded** for `vm-batch` on the connected Veeam server, including offline points.
- **No backup or copy attempts are recorded** for this workload. Consequently, there is no latest completed attempt, successful primary backup, or successful copy to cite.
- The job is currently **Running at 15%**, with `last_result: Failed`. That is **job-level state** and does not establish a specific outcome for `vm-batch`. The reported last run was **2026-12-25 18:35:10.473201 +01:00**, and the next scheduled run is **2026-12-26 02:00:00 +01:00**.
- **LAB-PRIMARY is online**, with approximately **1,327.5 GB free**, but repository availability does not prove that `vm-batch` has recoverable data.

**Bottom line:** the VM is configured for protection, but the available records provide **no positive recovery evidence**. A recorded restore point—and ideally a successful restore verification—would be needed to substantiate recoverability.