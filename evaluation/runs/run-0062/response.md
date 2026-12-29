I'll look up `vm-db` and pull its status, attempt history, and restore points.


Now the restore points and the attempt history for confirmation.


Let me verify the repository state, since the copy point's repository shows offline.


## Answer

**The latest completed backup attempt for `vm-db` failed** — "Could not create VM snapshot," and it produced no restore point. The last successful primary backup is from **2026-12-25 02:01–02:07 (+01:00)**, about 12.5 hours before the failure. There is also a newer attempt running right now.

---

### 1. Latest completed attempt — Failed

| Field | Value |
|---|---|
| Attempt ID | `80000000-…-000000000006` (session `70000000-…-000000000005`) |
| Job | Production VM Backup (`30000000-…-000000000001`), backup kind: **primary** |
| State / result | Stopped / **Failed** |
| Veeam message | **"Could not create VM snapshot"** |
| Start | 2026-12-25T06:01:04.451002+01:00 |
| End | 2026-12-25T06:04:06.895182+01:00 (ran ~3 min) |
| Restore point created | **none** (`restore_point_id: null`) |
| Bytes transferred | 0 |

That message is what Veeam reported; the tools don't establish why the snapshot failed.

**Note there is a newer attempt still in progress**, so the failure above is the latest *completed* one, not the latest attempt overall:

- Attempt `80000000-…-000000000007`: state **Working**, started **2026-12-25T18:36:03.513802+01:00**, no end time, no result, 0 bytes transferred, no restore point yet. Its outcome is not known.

### 2. Last successful primary backup

| Field | Value |
|---|---|
| Attempt ID | `80000000-…-000000000003` |
| Job | Production VM Backup — primary |
| Start / end | 2026-12-25T02:01:04.184323+01:00 → 2026-12-25T02:07:09.886090+01:00 |
| Result | Success |
| Restore point | `50000000-…-000000000003` — **Increment**, created 2026-12-25T02:06:18.865441+01:00 |
| Repository | **LAB-PRIMARY**, online |
| Transferred | 2,147,483,648 bytes (2 GiB) |

The scheduled job runs daily at 02:00 (+01:00) with 14-day retention. The 06:01 and 18:36 attempts fall outside that configured schedule — an observation from the data, not an explanation of the failure.

### 3. Recovery options Veeam lists

All four recorded restore points advertise the same operations — `StartEntireVmRestore`, `StartFCDInstantRecovery`, `StartViVMInstantRecovery`, `StartFlrRestore` — and all show malware status **Clean**. Newest first:

| Created (+01:00) | Type | Source job | Kind | Repository | Repo online |
|---|---|---|---|---|---|
| 2026-12-25T02:19:12.164321 | Full | Offsite Database Copy | **copy** | LAB-OFFSITE | **No** |
| 2026-12-25T02:06:18.865441 | Increment | Production VM Backup | primary | LAB-PRIMARY | Yes |
| 2026-12-23T02:07:12.412650 | Increment | Production VM Backup | primary | LAB-PRIMARY | Yes |
| 2026-12-22T02:08:24.502170 | Full | Production VM Backup | primary | LAB-PRIMARY | Yes |

Two caveats on those advertised options:

- **The newest point overall is a copy, not a primary**, and its repository **LAB-OFFSITE is offline** (S3-compatible, 504 of 512 GB used, 98.44%, 8 GB free). So the newest point carrying those operations is not currently on an online repository.
- **The newest usable primary point is the 2026-12-25 02:06 increment on LAB-PRIMARY**, which is online (720.5 of 2048 GB used, 35.18%). Advertised operations are not a guarantee that a restore will succeed — the tools report what Veeam lists, not restore test results.

### Gaps worth flagging

- The 02:00 primary on 2026-12-25 succeeded and its copy also succeeded (2,012:12:26 → 02:20:17, 20 GiB, point `50000000-…-000000000004`), but **no primary point exists for 2026-12-24** in the recorded list, and nothing was created by the 06:01 failure. Only the 4 points shown above are recorded for `vm-db`.
- Job-level state differs from the workload-level picture: the Production VM Backup job shows **status Running, progress 15%, last_result Failed, last_run 2026-12-25T18:35:10.473201+01:00, next_run 2026-12-26T02:00:00+01:00**. That job-level state covers `vm-db`, `vm-web`, and `vm-batch`, so it does not by itself prove anything about the other two VMs.