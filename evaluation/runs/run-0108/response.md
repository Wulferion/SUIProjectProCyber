I'll start by checking repository state and job configuration.


Two repositories stand out. Let me inspect job configuration to identify which workloads are tied to them.


Now let me look at workload-level outcomes and restore points to see what's actually affected.


## Answer

One repository meets your criteria: **LAB-OFFSITE** (S3-compatible). It is both **98.44% utilized and offline**. **LAB-PRIMARY** is healthy at 35.18% and online, so it is not in scope.

Reference time for all ages below: **2026-12-28 18:18 +01:00**.

### Repository state

| Repository | Type | Used / Capacity | Free | Utilization | Online | Flag |
|---|---|---|---|---|---|---|
| LAB-OFFSITE | S3Compatible | 504.0 / 512.0 GB | **8.0 GB** | **98.44%** | **false** | Over 80% **and** offline |
| LAB-PRIMARY | WinLocal | 720.5 / 2048.0 GB | 1327.5 GB | 35.18% | true | OK |

### Jobs touching the affected repository

| Job | Type | State | Last result / run | Included in scope |
|---|---|---|---|---|
| Offsite Database Copy | BackupCopy | Stopped, enabled, schedule Immediate/Continuous, `next_run` none | Success, 2026-12-25 02:12:06 +01:00 | **Writes to LAB-OFFSITE** |
| Production VM Backup | VSphereBackup (primary) | Running, last_result **Failed**, 15% | Failed, last_run 2026-12-25 18:35:10 +01:00 | Not affected — writes to LAB-PRIMARY |

The copy job sources from *Production VM Backup* and **excludes** vm-web and vm-batch, so the offsite scope is **vm-db only**.

### Workloads affected

| Workload | In offsite scope? | Offsite points | Impact |
|---|---|---|---|
| **vm-db** (100 GB) | Yes | 1 — full point `…0004`, created 2026-12-25 02:19:12 +01:00, on LAB-OFFSITE, `repository_online: false` | **Affected.** Offsite copy is the only workload impacted |
| vm-web (20 GB) | No — excluded by copy job config | 0 (by design) | Not affected by LAB-OFFSITE |
| vm-batch (40 GB) | No — excluded by copy job config | 0 (by design) | Not affected by LAB-OFFSITE |

**What this means for vm-db:** its offsite durable copy is the single full restore point dated **2026-12-25 02:19 +01:00**. Veeam advertises restore operations (`StartEntireVmRestore`, instant recovery, FLR) for that point, but the repository backing it is **offline**, so those advertised operations do not establish that a restore would succeed. The copy job retains 7 restore points; only 1 exists offsite, and the job has not produced a new one since 2026-12-25 02:12 +01:00. Primary protection is separate and unaffected: vm-db has 3 points on LAB-PRIMARY (22 Dec full, 23 Dec and 25 Dec increments), all malware status Clean, repository online.

### Free space remaining

- **LAB-OFFSITE: 8.0 GB** — against a 100 GB source VM, that is no meaningful headroom for a new copy point even if the repository comes online.
- LAB-PRIMARY: 1327.5 GB free (not constrained).

### Items worth verifying (reported, not diagnosed)

1. **Stale-looking job state:** *Production VM Backup* reports `status: Running` with a session start of 2026-12-25 18:35–18:36 +01:00 while `last_result` is Failed — roughly three days before the reference time. Veeam did not state a cause; I did not find one.
2. **vm-db primary failures:** the 2026-12-25 06:01–06:04 +01:00 attempt failed with the message *"Could not create VM snapshot"*. A newer attempt for vm-db (session `…0006`) is still in state Working with 0 bytes transferred.
3. **vm-batch has no attempt records at all**, despite being in the *Production VM Backup* include list. The connected server returned no history, latest attempt, or restore points for it — that is missing information rather than confirmation it was never backed up.
4. On the copy job's `Stopped` status: a stopped job is not necessarily disabled, and this one is configured `enabled: true` with a Continuous schedule but no `next_run`. The offline repository is a plausible blocker for copies, but I have no tool evidence attributing the stopped state to it.