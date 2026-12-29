I'll look this workload up on the connected Veeam server.


## Answer: No — `s-nonexistent1` is not shown as protected, and there's no last-backup time available

**What the tools returned**

| Lookup | Result |
|---|---|
| `search_workloads` for `s-nonexistent1` | Empty list — no matching workload |
| `search_workloads` for fragment `nonexistent` | Empty list — no partial matches either |
| `get_workload_backup_status` for `s-nonexistent1` | Error: `No backup object found for 's-nonexistent1'.` |

**What this means**

- **Protection:** No backup object with that name exists in Veeam's records on this connected server, so I can't confirm any protection for it.
- **Last backed up:** There is no recorded backup attempt for it, so no last-backup timestamp can be given.

**Important caveats**

- The empty search is a successful result, not a tool failure — but it only means no matching backup object was found *on this connected server*. It is not proof the VM doesn't exist elsewhere, nor that it doesn't exist in the vSphere/hypervisor inventory at all. A VM that was never added to a job simply won't appear as a backup object.
- The error message came from the discovery call itself (no backup object), not from Veeam reporting a failed task.

**For context, the jobs currently on this server**

| Job | Type | State | Last result | Last run | Repository |
|---|---|---|---|---|---|
| Production VM Backup | VSphereBackup | Running (15%) | Failed | 2026-12-25 18:35:10 +01:00 | LAB-PRIMARY |
| Offsite Database Copy | BackupCopy | Stopped (100%) | Success | 2026-12-25 02:12:06 +01:00 | LAB-OFFSITE |

Job-level state reflects all VMs in the job, so it doesn't tell us anything about this specific workload.

**Suggested next steps:** check the spelling of the VM name, and if you can share the exact name as it appears in vSphere (or the backup-object UUID), I can re-run the lookup. If the intent is to confirm it's intentionally excluded, I'd need the correct name first — current configuration for a workload only shows job membership for objects Veeam already knows about.