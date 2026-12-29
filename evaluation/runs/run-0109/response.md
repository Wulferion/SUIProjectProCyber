I'll start by checking repository state and job configuration together.


Two findings already stand out. Let me get the job details to identify affected workloads.


The offsite job copies from the primary job with two VMs excluded, so let me confirm the actual workload scope and check recent task outcomes.


`vm-db` is the one VM actually inside the offsite copy scope — the copy job excludes `vm-web` and `vm-batch`. Let me confirm per-workload status and where the copied restore points live.




Let me confirm the reference time and check whether the other workloads have any restore points at all.


## Answer

Only **one** repository matches your criteria — **LAB-OFFSITE**, which is *both* 98.44% utilized *and* offline. **LAB-PRIMARY** is healthy and is not implicated by either condition.

Reference time: **2026-12-28 18:19 +01:00** (Europe/Prague); repository figures are a point-in-time reading at query time.

| Repository | Type | Capacity | Used | **Free** | Utilized | Online | Flag |
|---|---|---|---|---|---|---|---|
| **LAB-OFFSITE** | S3Compatible | 512 GB | 504 GB | **8.0 GB (1.6%)** | **98.44%** | **No** | Over 80% **and** offline |
| LAB-PRIMARY | WinLocal | 2048 GB | 720.5 GB | 1327.5 GB (64.8%) | 35.18% | Yes | — |

**Free space remaining:** 8.0 GB on LAB-OFFSITE; 1,327.5 GB on LAB-PRIMARY. Note the 8.0 GB figure is the last recorded value — an offline repository cannot be re-measured, so current real free space is unknown.

## Affected job

**Offsite Database Copy** (`30000000-…-0002`) — Backup **Copy** job (secondary, not primary)
- Configured destination: LAB-OFFSITE · **Enabled: true** · Schedule: Immediate / *Continuous* · Retention: 7 restore points
- Job state: `Stopped`, last result `Success`, last run **2026-12-25 02:12:06 +01:00**, `next_run: null`
- `Stopped` here does **not** mean disabled — the job is enabled; it has no fixed next run because its schedule is Continuous.
- Source: job *Production VM Backup*, with **vm-web and vm-batch explicitly excluded**.

## Affected workloads

| Workload | In copy scope? | Latest copy outcome | Offsite restore points | Latest primary backup |
|---|---|---|---|---|
| **vm-db** (vm-1201) | Yes | Success, **2026-12-25 02:12:26 → 02:20:17 +01:00**, 20 GiB, point `50000000-…-0004` | **1** (Full, created 02:19:12 +01:00) | Success 2026-12-25 02:01–02:07 +01:00 → point `50000000-…-0003` on LAB-PRIMARY |
| **vm-web** (vm-1202) | **No** — excluded | None | 0 | Success 2026-12-25 02:02–02:10 +01:00 → point `50000000-…-0005` on LAB-PRIMARY |
| **vm-batch** (vm-1203) | **No** — excluded | None | 0 | **None recorded; no restore points at all** |

So the real exposure is **narrower than the job name suggests**: only **vm-db** depends on LAB-OFFSITE. vm-web and vm-batch are excluded from the copy job, so its failure/offline state does not reduce their protection — their single restore point each exists only on LAB-PRIMARY (vm-batch has none anywhere).

Also: **no successful copy has been recorded since 2026-12-25 02:20 +01:00 — roughly 3 days 16 hours before the reference time** — and the job reports no next run.

## Caveats and missing information

- **The offsite point is not proven recoverable.** vm-db's offsite point carries `repository_online: false` and advertises `StartEntireVmRestore`/instant-recovery/FLR operations. Advertised operations plus a listed point do not establish that a restore will succeed while the repository is offline. I could not verify it.
- **LAB-OFFSITE going offline is not confirmed as the cause** of the stalled copy job. `out_of_date` is null and no tool result states when it went offline or why. I'm not attributing a cause.
- **Do not link the current failure to capacity.** The running job *Production VM Backup* (`last_result: Failed`, 15% progress) writes to **LAB-PRIMARY**, which is online at 35% used. Its per-VM evidence is a snapshot problem, not storage: vm-db's last completed attempt (2026-12-25 06:01–06:04 +01:00) reports **"Could not create VM snapshot"** with 0 bytes transferred and no restore point created.
- **Stale in-progress attempt:** vm-db has a task in state `Working` started **2026-12-25 18:36:03 +01:00** with no end time and 0 bytes transferred — about 24 hours before the reference time. That is reported as still in progress, not failed, so its outcome is unknown. Note the job-level `last_result: Failed` can reflect other VMs in the same job, so I relied on per-workload task results above.
- Depth of offsite protection is thin: **one** full restore point for one VM, on a repository with 8.0 GB free and offline, against a 7-restore-point retention policy that is not being met.