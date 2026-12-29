I'll look up `vm-db` and its backup configuration.


Both jobs are confirmed members. Let me check the repositories and whether copies are actually being produced.


The offsite repository shows offline. Let me check the attempt history and job states to see how current the copy is.


## Short answer

Yes — `vm-db` is in **both** a primary backup job and a backup copy job, and both jobs are enabled and have succeeded at least once. So redundancy is genuinely configured and one copy restore point has actually been created. Two caveats: the offsite copy repository is currently reported **offline** (and 98.44% full), and the primary job's most recent completed attempt **failed**.

## The two jobs

| | Primary | Secondary (copy) |
|---|---|---|
| Job | `Production VM Backup` (type `Backup`) | `Offsite Database Copy` (type `BackupCopy`) |
| Job ID | `30000000-…-000000000001` | `30000000-…-000000000002` |
| Enabled | yes | yes |
| Repository | `LAB-PRIMARY` — WinLocal, **online**, 720.5 / 2048 GB used (35.18%) | `LAB-OFFSITE` — S3Compatible, **offline**, 504 / 512 GB used (98.44%, 8 GB free) |
| Retention | 14 **days** | 7 **restore points** |
| GFS | disabled (no weekly/monthly/yearly) | disabled |
| Schedule | daily 02:00, every day | Immediate / continuous |
| Current job state | **Running** (15%), last_run 2026-12-25 18:35:10 +01:00, last_result **Failed** | Stopped, last_result Success, last_run 2026-12-25 02:12:06 +01:00, progress 100% |

The copy job's source is the `Production VM Backup` job itself, with `vm-web` and `vm-batch` excluded — so `vm-db` is the **only** workload being copied. Transaction-log copy is off.

## Restore points actually recorded

| Time (offset) | Type | Job | Repository | Repo online |
|---|---|---|---|---|
| 2026-12-25 02:19:12 +01:00 | Full | Offsite Database Copy | LAB-OFFSITE | **false** |
| 2026-12-25 02:06:18 +01:00 | Increment | Production VM Backup | LAB-PRIMARY | true |
| 2026-12-23 02:07:12 +01:00 | Increment | Production VM Backup | LAB-PRIMARY | true |
| 2026-12-22 02:08:24 +01:00 | Full | Production VM Backup | LAB-PRIMARY | true |

So: 3 primary points on `LAB-PRIMARY`, 1 copy point on `LAB-OFFSITE`.

## What the attempt history shows

- 2026-12-25 02:01:04 → 02:07:09 +01:00 — primary, **Success**, produced the 02:06 increment (2 GiB transferred).
- 2026-12-25 02:12:26 → 02:20:17 +01:00 — copy, **Success**, produced the 02:19 full copy point (20 GiB transferred), 7 minutes after the primary point.
- 2026-12-25 06:01:04 → 06:04:06 +01:00 — primary, **Stopped / Failed**, message as Veeam reported it: `"Could not create VM snapshot"`; no restore point created, 0 bytes transferred.
- 2026-12-25 18:36:03 +01:00 — primary, **Working** (in progress, no end time yet); no restore point created yet, 0 bytes transferred.

## Things worth your attention

1. **The copy exists but its repository is offline.** The redundancy is real as recorded, but a restore point on an offline repository — and an advertised `StartEntireVmRestore` operation — doesn't prove it's restorable. `LAB-OFFSITE` availability would need to be rechecked before relying on it.
2. **Copy retention says 7 restore points; only 1 is recorded.** That is well under the configured retention. I can't tell from these tools whether older copies were pruned, never made, or the window is just short — the history returned shows only one copy attempt.
3. **`LAB-OFFSITE` has 8 GB free (98.44% full)**, and the single copy point transferred 20 GiB. Capacity headroom is very thin.
4. **No GFS on either job**, so there are no weekly/monthly/yearly long-term points for this database VM.
5. **Newest primary point is from 2026-12-25 02:06 +01:00**; the 06:01 attempt failed and the 18:36 attempt is still running. The most recent successful copy therefore rests on that 02:06 point.

I only queried `vm-db`; the evidence above is from the connected server's job, policy, restore-point, and attempt records, not a restore test.