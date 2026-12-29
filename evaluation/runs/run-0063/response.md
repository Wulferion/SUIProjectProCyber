I'll look up `vm-db`'s backup history, restore points, and status.


Let me check the repository states, since one restore point sits on a repository reported as offline.


## Latest completed attempt: failed

The most recent **completed** attempt for `vm-db` was a **primary** backup task in job **Production VM Backup**, and it **failed**:

| Field | Value |
|---|---|
| Result | Failed |
| Veeam message | `Could not create VM snapshot` |
| Started | 2026-12-25 06:01:04 +01:00 |
| Ended | 2026-12-25 06:04:06 +01:00 |
| Transfer | 0 bytes |
| New restore point | none (restore point ID not set) |

That is the message Veeam reported; it does not by itself establish why snapshot creation failed.

**There is also a still-open attempt.** A later primary task in the same job started **2026-12-25 18:36:03 +01:00** and is recorded as `Working` with **no end time** and 0 bytes transferred. The job's own state shows `Running` with `last_result: Failed` from a run at 18:35:10 +01:00 and 15% progress. As of the reference time (2026-12-28 16:41 UTC / 17:41 +01:00) it has been recorded as in progress for about three days with no update. I'm reporting the state as the tool shows it — I can't tell from this data whether it is genuinely still running or the record is stale.

## Last successful primary backup

| Field | Value |
|---|---|
| Job | Production VM Backup (backup job, primary) |
| Workload task | Success, `Success` |
| Started | 2026-12-25 02:01:04 +01:00 |
| Ended | 2026-12-25 02:07:09 +01:00 |
| Transferred | 2,147,483,648 bytes (~2 GiB) |
| Restore point | `5000...0003`, type **Increment**, created 2026-12-25 02:06:18 +01:00 |

So today's 02:01 run succeeded and produced a restore point; the 06:01 retry failed and produced none. The job's next scheduled run is **2026-12-26 02:00:00 +01:00**, which is already in the past relative to the reference time — the job shows no newer run recorded.

A separate **copy** also succeeded the same night: job **Offsite Database Copy** (backup copy, not a primary) ran 2026-12-25 02:12:26–02:20:17 +01:00, transferring ~20 GiB, creating point `5000...0004` (Full).

## Recovery points and listed recovery options

Four restore points are recorded for `vm-db`, newest first. All four list the same `allowed_operations`: **StartEntireVmRestore**, **StartFCDInstantRecovery**, **StartViVMInstantRecovery**, **StartFlrRestore** — i.e. full-VM restore, instant recovery (including Veeam CDP/FCD instant recovery), and file-level restore. Malware status is `Clean` on all four.

| Created (+01:00) | Type | Kind | Job | Repository | Repo online |
|---|---|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Copy | Offsite Database Copy | LAB-OFFSITE | **No** |
| 2026-12-25 02:06:18 | Increment | Primary | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-23 02:07:12 | Increment | Primary | Production VM Backup | LAB-PRIMARY | Yes |
| 2026-12-22 02:08:24 | Full | Primary | Production VM Backup | LAB-PRIMARY | Yes |

**Caveat on the copy point:** the offline copy point is the newest point overall, and it is a Full — but its repository **LAB-OFFSITE** is reported offline (S3-compatible, 504 of 512 GB used, 98.44% utilized). Veeam advertising instant recovery and full-VM restore for that point is not evidence those operations would succeed while the repository is offline. The newest point on an online repository is the 2026-12-25 02:06:18 +01:00 increment on LAB-PRIMARY (720.5 of 2048 GB used, 35.18%).

**Caveat on incrementals:** the two 2026-12-25 and 2026-12-23 points are increments in the chain rooted at the 2026-12-22 Full, so recovering from them depends on that chain being intact — the tool output doesn't verify that.

If you want, I can pull the job configuration and policy (schedule, retention, destination) for Production VM Backup to check what should have run between 12-25 and now.