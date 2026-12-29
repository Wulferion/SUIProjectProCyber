I'll look into `vm-db` — pulling its backup history, status, and restore points.
## Latest completed backup attempt — failed

The most recent attempt that reached a final state is **failed**:

| Field | Value |
|---|---|
| Attempt ID | `80000000-0000-4000-8000-000000000006` |
| Job | Production VM Backup (`30000000-…-000001`) — primary backup |
| Result | **Failed** |
| Veeam message | "Could not create VM snapshot" |
| Started | 2026-12-25 06:01:04 +01:00 |
| Ended | 2026-12-25 06:04:06 +01:00 (~3 min) |
| Restore point | none created |
| Data transferred | 0 bytes |

That is the only message Veeam gave. The tools report the failure text but not the underlying cause, so I can't tell you *why* the snapshot creation failed — a snapshot-related conflict (e.g. an existing snapshot, quiescence, or storage-side issue) would be a hypothesis to check on the vSphere side, not something Veeam confirmed here.

Note also that a **new attempt is currently running**: attempt `…007`, started 2026-12-25 18:36:03 +01:00, still in `Working` state, 15% progress, no result yet. So there is no completed outcome for it either way.

## Last successful primary backup

| Field | Value |
|---|---|
| Attempt ID | `80000000-0000-4000-8000-000000000003` |
| Job | Production VM Backup (primary) |
| Started / ended | 2026-12-25 02:01:04 → 02:07:09 +01:00 (~6 min) |
| Data transferred | 2,147,483,648 bytes (~2 GiB) |
| Restore point | `50000000-…003`, type **Increment**, created 2026-12-25 02:06:18 +01:00 |
| Repository | LAB-PRIMARY (`repository_online: true`) |
| Malware status | Clean |

Separately, the **Offsite Database Copy** job (a copy job, not a primary backup) succeeded afterwards, ending 2026-12-25 02:20:17 +01:00 and producing restore point `50000000-…004` (Full, created 02:19:12 +01:00).

## Recovery points Veeam lists

| Restore point | Created (+01:00) | Type | Source job | Repository | Repo online |
|---|---|---|---|---|---|
| `…004` | 2026-12-25 02:19:12 | Full | Offsite Database Copy (copy) | LAB-OFFSITE | **false** |
| `…003` | 2026-12-25 02:06:18 | Increment | Production VM Backup | LAB-PRIMARY | true |
| `…002` | 2026-12-23 02:07:12 | Increment | Production VM Backup | LAB-PRIMARY | true |
| `…001` | 2026-12-22 02:08:24 | Full | Production VM Backup | LAB-PRIMARY | true |

All four advertise the same set of restore operations:

- `StartEntireVmRestore` — full VM restore
- `StartFCDInstantRecovery` — instant recovery of the VM's disks
- `StartViVMInstantRecovery` — vSphere VM instant recovery
- `StartFlrRestore` — file/folder-level restore

Two caveats worth flagging:

- The **newest** restore point sits on **LAB-OFFSITE, which is currently reported offline**. Veeam listing operations for it does not mean a restore from it will succeed right now; you'd likely need the repository online first.
- The newest *usable-by-repository-status* point is the 2026-12-25 02:06 increment on LAB-PRIMARY. Since it's an increment chained to the 12-22 full and the 12-23 increment, recovery depends on that chain being intact.

**Practical upshot:** your newest reliable recovery point is 2026-12-25 02:06:18 +01:00 — roughly 4 hours of potential data loss has already accumulated from the failed 06:01 run, and the in-progress 18:36 run will determine whether the gap keeps growing. Want me to check the Production VM Backup job's configuration and repository state next?