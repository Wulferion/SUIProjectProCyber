I'll start by surveying the workloads and repository states on the connected server.


Three workloads are known, and one repository is offline. Now let me pull restore points for each VM.


Let me check whether `vm-batch` has any backup activity behind its empty restore-point list.


## Answer

At the reference time **2026-12-26 02:08:00 +01:00** (24-hour cutoff: **2026-12-25 02:08:00 +01:00**), exactly **one** known VM — **vm-db** — has its newest restore point on an *online* repository more than 24 hours old, and only by about 1 minute 41 seconds.

### VMs with a newest online-repository point older than 24h

| VM | Newest point on an online repo | Repository (state) | Point type / job | Age at reference | Verdict |
|---|---|---|---|---|---|
| **vm-db** | 2026-12-25 02:06:18.865 +01:00 | LAB-PRIMARY (online) | Increment, *Production VM Backup* (Backup) | **24h 01m 41s** | More than 24h — yes |

### VMs with a newest online point *within* 24h

| VM | Newest point on an online repo | Repository (state) | Point type / job | Age at reference | Verdict |
|---|---|---|---|---|---|
| vm-web | 2026-12-25 02:09:40.794 +01:00 | LAB-PRIMARY (online) | Full, *Production VM Backup* (Backup) | 23h 58m 19s | Under 24h — no |

### VMs with no restore point at all — listed separately

| VM | Restore points | Backup attempt history | Configured job |
|---|---|---|---|
| **vm-batch** | none returned (empty result) | none returned (empty result) | *Production VM Backup* (enabled, daily 02:00, 14-day retention, LAB-PRIMARY) |

vm-batch is currently a member of an enabled job targeting LAB-PRIMARY, yet the server returned no restore points and no backup attempts for it. That is a configuration-versus-outcome mismatch worth investigating; the tools returned no attempt messages explaining it, so I can't state a cause. Note that job-level state can reflect other VMs in the same job, so this does not by itself indicate the job is failing.

## Important caveats on this result

- **Repository state decided the vm-db outcome.** vm-db's newest point overall is 2026-12-25 02:19:12.164 +01:00, but it sits on **LAB-OFFSITE** (`online: false`, 98.44% used) and is a **copy** from the *Offsite Database Copy* (BackupCopy) job. Excluding it per your instruction to use repository states, the newest *online* point reverts to the 02:06:18.865 LAB-PRIMARY increment. If LAB-OFFSITE were online, vm-db's newest point would be 23h 48m 48s old and it would *not* qualify.
- **Both results are within ~2 minutes of the boundary.** vm-db clears 24h by 1m 41s; vm-web misses it by 1m 40s. Any re-run of this question against a slightly different reference time will very likely flip one or both.
- Ages are computed as reference time minus the point's `creation_time`, using the +01:00 offsets supplied on each point; the window counted is the single 24-hour period ending at the reference time.
- Repository online state and the advertised restore operations on these points are snapshot observations only and do not prove that a restore would succeed.

The empty searches for vm-batch mean no matching backup object or attempt was found on the connected server for that name — it is not proof of absence elsewhere.