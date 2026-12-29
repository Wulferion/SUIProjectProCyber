## Short answer

`vm-batch` **is included in a backup job** ("Production VM Backup"), but there is **currently no evidence it can be recovered** — the VM has no recorded backup attempts and no restore points on the connected server.

## Policy / job coverage (configuration)

| Item | Value |
|---|---|
| Job | **Production VM Backup** (Backup, enabled, VMs included explicitly) |
| Schedule | Daily at 02:00 local time, every day |
| Retention | 14 days (GFS disabled) |
| Repository | **LAB-PRIMARY** (WinLocal, 2 TB, 35.2% used, **online**) |
| vm-batch inclusion | Explicitly listed as an included VM (vm-1203, 40 GB) |

## Runtime evidence — currently negative

| Evidence | Result |
|---|---|
| Backup history for `vm-batch` | **Empty** — no recorded attempts at all |
| Restore points for `vm-batch` | **None recorded** |
| Job state | **Running** now (15% progress), but **last result: Failed** (last run 2026-12-25 18:35:10 +01:00); next run 2026-12-26 02:00 +01:00 |
| VM-level success history | No successful primary or copy backup for this VM |

## Interpretation

- **Configuration says it should be protected**, but configuration alone is not proof of recoverability.
- The job's last completed result was **Failed**, and no VM-specific backup attempt for `vm-batch` is recorded, so there is **no restore point to recover from**. The job is currently running (session `70000000-...-0006`), so the outcome of that run is not yet known.
- The target repository **LAB-PRIMARY is online with plenty of free space (1,327 GB free)**, so capacity/availability is not an obstacle — but an online repository does not make an absent restore point restorable.
- Note: the secondary repository **LAB-OFFSITE is offline** and 98.4% full, and it isn't used by this job anyway.

## Recommended next steps

1. Re-check the workload after the currently running session finishes (or after the 2026-12-26 02:00 run) to see if a restore point is created.
2. Investigate why the last run failed — the tool data shows the failure but not its cause; the Veeam console session log would.

If you'd like, I can re-check `vm-batch` later or set up a reminder/automation to re-verify once the running job completes.