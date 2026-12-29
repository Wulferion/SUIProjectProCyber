I'll look up the restore points for `vm-db` and the repository states so I can tell you which points sit on online repositories.
`vm-db` has **4 recorded restore points**.

- **Oldest:** 2026-12-22 02:08:24 +01:00 — Full, from job *Production VM Backup* (LAB-PRIMARY)
- **Newest:** 2026-12-25 02:19:12 +01:00 — Full, from copy job *Offsite Database Copy* (LAB-OFFSITE)

| Creation time (+01:00) | Type | Job | Repository | Repo online |
|---|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Offsite Database Copy (copy) | LAB-OFFSITE | ❌ offline |
| 2026-12-25 02:06:18 | Increment | Production VM Backup | LAB-PRIMARY | ✅ online |
| 2026-12-23 02:07:12 | Increment | Production VM Backup | LAB-PRIMARY | ✅ online |
| 2026-12-22 02:08:24 | Full | Production VM Backup | LAB-PRIMARY | ✅ online |

**Newest point on an online repository:** the **2026-12-25 02:06:18 +01:00** increment from *Production VM Backup* on **LAB-PRIMARY** (online). The absolute newest point (02:19:12, the offsite copy) sits on LAB-OFFSITE, which is currently offline — so it isn't recoverable right now.

Note: an online repository and the listed restore operations don't guarantee a restore will succeed; I'm only reporting recorded state.