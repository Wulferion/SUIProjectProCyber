I'll look up the restore points for `vm-db`.


## `vm-db` — restore points recorded

**4 restore points** are recorded for `vm-db`: 3 from the primary backup job and 1 from a backup copy job.

| Created | Type | Job | Job type | Backup | Repository | Repo online |
|---|---|---|---|---|---|---|
| 2026-12-25 02:19:12 +01:00 | Full | Offsite Database Copy | BackupCopy | Offsite Database Copy | LAB-OFFSITE | ✗ offline |
| 2026-12-25 02:06:18 +01:00 | Increment | Production VM Backup | Backup | Production VM Backup | LAB-PRIMARY | ✓ online |
| 2026-12-23 02:07:12 +01:00 | Increment | Production VM Backup | Backup | Production VM Backup | LAB-PRIMARY | ✓ online |
| 2026-12-22 02:08:24 +01:00 | Full | Production VM Backup | Backup | Production VM Backup | LAB-PRIMARY | ✓ online |

### Direct answers

- **Oldest point:** 2026-12-22 02:08:24 +01:00 — a Full from `Production VM Backup` on `LAB-PRIMARY`.
- **Newest point overall:** 2026-12-25 02:19:12 +01:00 — a Full from the `Offsite Database Copy` job on `LAB-OFFSITE`. **However, `LAB-OFFSITE` is currently offline** (S3-compatible, 98.44% full, 8 GB free of 512 GB).
- **Newest point on an online repository:** 2026-12-25 02:06:18 +01:00 — an Increment from `Production VM Backup` on `LAB-PRIMARY` (WinLocal, online, 35.18% used).

So the most recent *retrievable* point is roughly 13 minutes older than the newest recorded point, because the newest one — the only copy in the offsite chain — sits on a repository that is not online right now. Note that a copy job recording a point does not mean the copy is currently reachable, and the repository only holds that single point of `vm-db`.

### Caveats

- All four points are marked malware status "Clean" and each advertises `StartEntireVmRestore`, instant recovery and FLR operations. Those are advertised capabilities only — they do not confirm that a restore would succeed. Notably, `LAB-OFFSITE` is offline and nearly full, so restoring from that point is not something the current state supports.
- Point counts here are what Veeam has recorded; retention or offline status was not re-verified against job configuration.