I'll start by finding the known workloads on the connected server.


Three VMs are known. Repository state at snapshot time: **LAB-PRIMARY online**, **LAB-OFFSITE offline**. Now let me pull restore points for each VM.


Three VMs found. Let me corroborate the vm-batch case (no restore points) before reporting.


## Answer

**One VM meets the criterion: `vm-db`** — and only just (by under 2 minutes). Reference time: **2026-12-26 02:08 +01:00**; threshold: newest restore point on an *online* repository created before **2026-12-25 02:08 +01:00**.

Repository state in this snapshot: `LAB-PRIMARY` online, `LAB-OFFSITE` **offline** (98.44% full).

| VM | Newest point on an online repo | Repo / job | Type | Age at 02:08 +01:00 | >24h? |
|---|---|---|---|---|---|
| vm-db | 2026-12-25 02:06:18 +01:00 | LAB-PRIMARY (online) — "Production VM Backup" (Backup) | Increment | 24h 01m 42s | **Yes** |
| vm-web | 2026-12-25 02:09:40 +01:00 | LAB-PRIMARY (online) — "Production VM Backup" (Backup) | Full | 23h 58m 20s | No |

### Why vm-db is listed but "barely"
- `vm-db` has a *newer* point — 2026-12-25 02:19:12 +01:00, Full — but it is the **backup copy** "Offsite Database Copy" on `LAB-OFFSITE`, which reports `repository_online: false`. It is excluded because you asked for points on an online repository.
- Its newest point on the online repository `LAB-PRIMARY` is the 02:06:18 increment, which crosses the 24-hour line by 1m 42s.
- For context, `vm-db`'s older online points: 2026-12-23 02:07:12 +01:00 (Increment) and 2026-12-22 02:08:24 +01:00 (Full), both on LAB-PRIMARY.

### Why vm-web is not listed
Its only restore point, 2026-12-25 02:09:40 +01:00 (Full) on online `LAB-PRIMARY`, is 23h 58m 20s old — 100 seconds inside the window. It will fall outside the 24-hour window at about 2026-12-26 02:09:40 +01:00, so a re-check a few minutes later would list it too.

### VMs without a restore point (separate list)
| VM | Restore points found | Notes |
|---|---|---|
| vm-batch | **None** (empty successful result) | Member of "Production VM Backup" (enabled) per current configuration. No workload-level attempts recorded (latest attempt / latest completed attempt / latest successful primary / copy are all null), and no backup or copy attempts in the window from 2026-12-18 00:00 +01:00 onward. |

On `vm-batch`, the job it belongs to reports job-level status **Running**, last result **Failed**, last run 2026-12-25 18:35:10 +01:00, progress 15%, next run 2026-12-26 02:00:00 +01:00. That is **job-level** state (it can reflect other VMs in the job) and does not establish what happened to vm-batch itself; vm-batch has no VM-level task outcomes to report.

### Caveats
- An empty search result means no matching backup object was found on this connected server for `vm-batch`; it is not proof of absence elsewhere (e.g. on the offline LAB-OFFSITE repository, whose contents cannot be fully assessed while offline).
- Restore points for `vm-db` and `vm-web` advertise instant-recovery and file-level restore operations with malware status Clean, but an advertised operation plus an online repository does not by itself prove a restore will succeed.
- The three VMs above are what `search_workloads` returned as known workloads on this server; this reflects the connected server's visible inventory only.