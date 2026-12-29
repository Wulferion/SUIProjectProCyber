I’ll check `vm-db`’s confirmed job memberships and restore points, then verify each job’s repository and retention configuration.
**Yes—`vm-db` has separate primary and secondary backup chains on different repositories.** However, only the primary repository is currently online, so these are not two currently online copies.

| Role | Job and source | Repository | Retention policy | Latest recorded restore point |
|---|---|---|---|---|
| **Primary backup** | **Production VM Backup** — daily at 02:00 local time | **LAB-PRIMARY** — Windows local; **online** | **14 days**; GFS retention disabled | **2026-12-25 02:06:18 +01:00**, Increment |
| **Secondary copy** | **Offsite Database Copy** — copies from **Production VM Backup**; immediate/continuous schedule | **LAB-OFFSITE** — S3-compatible; **offline** | **7 restore points**; GFS retention disabled | **2026-12-25 02:19:12 +01:00**, Full |

Additional operational context:

- Both jobs are **enabled**. The copy job is currently **Stopped**, with its last job-level result reported as **Success**; stopped does not necessarily mean disabled.
- **LAB-OFFSITE** is reported **offline**, with only **8 GB free of 512 GB** (98.44% utilized).
- The restore-point records demonstrate that separate copies have been created, including the offline secondary point, but they **do not prove that either copy is currently recoverable**.