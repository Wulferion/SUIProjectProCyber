I'll look up the backup policies for both workloads. Let me start by resolving them.
Both resolved. Now pulling their policies.
## Summary

The two VMs share an identical primary backup job and destination. The one real difference is that **`vm-db` has a second copy job to an offsite repository, and that repository is currently offline and nearly full.**

### Side-by-side

| | `vm-db` | `vm-web` |
|---|---|---|
| **Primary job** | Production VM Backup (Backup) | Production VM Backup (Backup) |
| **Schedule** | Daily 02:00 local, every day | Daily 02:00 local, every day |
| **Retention** | 14 days | 14 days |
| **GFS** | Disabled | Disabled |
| **Destination** | LAB-PRIMARY | LAB-PRIMARY |
| **Copy job** | Offsite Database Copy (BackupCopy), continuous/immediate | *none* |
| **Copy retention** | 7 restore points | — |
| **Copy destination** | LAB-OFFSITE | — |

Both VMs are members of the same primary job, so their schedule and retention are inherited from one shared configuration rather than set separately — changing the policy would affect both.

### Repository destinations

| Repository | Type | Online | Used / Capacity | Free | Utilization |
|---|---|---|---|---|---|
| LAB-PRIMARY | WinLocal | ✅ Yes | 720.5 / 2048 GB | 1327.5 GB | 35.2% |
| LAB-OFFSITE | S3Compatible | ❌ **Offline** | 504 / 512 GB | **8.0 GB** | 98.4% |

### Things worth your attention

- **LAB-OFFSITE is offline.** `vm-db`'s copy job points at it. I haven't checked whether recent copy attempts have actually failed, but the target is not currently available. Say the word and I'll pull the backup history for `vm-db` to see what the last successful copy was.
- **LAB-OFFSITE is at 98.4% with 8 GB free.** With continuous copy runs, that leaves very little headroom, and retention there is counted in *restore points* (7), not days — so expiry depends on how many points are actually created.
- **Retention units differ between the two jobs** on `vm-db`: 14 *days* primary vs 7 *restore points* offsite. For the continuous copy job, that second form means retention is driven by run frequency rather than elapsed time.
- **`vm-web` has no offsite copy** at all, so its only recovery point is on the same primary repository as `vm-db`.

One caveat on all of the above: this is current job configuration only. Repository being online and a job being enabled don't establish that a restore or a recent run succeeded — I'd want to check restore points and task history to confirm actual recoverability.