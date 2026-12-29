I’ll collect the workload histories, restore points, current policies, and repository snapshot, then calculate the windowed success rates and RPO comparison.
Both workloads resolved uniquely. The qualifying completed primary attempts are 3 for `vm-db` (2 successful, 1 failed) and 1 for `vm-web` (successful); `vm-db` also has one unfinished primary attempt and one copy attempt, which are excluded from the primary success-rate calculation.
Correction to my interim count: the returned rows show **4** qualifying primary attempts for `vm-db`—**3 successes and 1 failure (75%)**—not 3 attempts. The exact RPO calculation also shows `vm-db` just misses 24 hours, while `vm-web` meets it.
# Veeam Backup Report: `vm-db` and `vm-web`

**Reporting reference:** December 26, 2026 at 02:08:00 **+01:00**  
**Attempt window:** November 26, 2026 at 02:08:00 through December 26, 2026 at 02:08:00 **+01:00** — 30 days.  
**Scope:** Records and configuration returned by the connected Veeam server. All timestamps below use **+01:00** unless otherwise stated.

## Executive summary

- **`vm-db`:** 3 successes from 4 qualifying primary attempts — **75.0% success**. Its newest restore point on an online repository was **24h 01m 41.134559s old**, narrowly missing the 24-hour point-age test.
- **`vm-web`:** 1 success from 1 qualifying primary attempt — **100.0% success**. Its newest qualifying restore point was **23h 58m 19.205982s old**, meeting the 24-hour test.
- Five restore points were recorded: four for `vm-db` and one for `vm-web`. Four reside on online `LAB-PRIMARY`; the `vm-db` offsite copy resides on offline `LAB-OFFSITE`.
- `Production VM Backup` was **Running** in the snapshot. A `vm-db` primary task was still **Working** and is excluded from the success rate. The latest completed `vm-db` primary attempt failed with Veeam’s message: **“Could not create VM snapshot.”**

## 1. Primary-attempt success rates

Only recorded **primary** attempts whose start **and finish** were strictly inside the 30-day window are counted. Success rate is:

`Successful completed primary attempts ÷ qualifying completed primary attempts × 100`

Copy attempts and unfinished attempts are excluded.

| Workload | Qualifying primary attempts | Success | Failed | Other completed results | Success rate |
|---|---:|---:|---:|---:|---:|
| `vm-db` | 4 | 3 | 1 | 0 | **75.0%** |
| `vm-web` | 1 | 1 | 0 | 0 | **100.0%** |

### Qualifying attempt detail

| Workload | Start | Finish | Result | Job |
|---|---|---|---|---|
| `vm-db` | Dec 22, 02:01:04.438174 | Dec 22, 02:09:07.250720 | Success | Production VM Backup |
| `vm-db` | Dec 23, 02:01:04.418218 | Dec 23, 02:08:10.448020 | Success | Production VM Backup |
| `vm-db` | Dec 25, 02:01:04.184323 | Dec 25, 02:07:09.886090 | Success | Production VM Backup |
| `vm-db` | Dec 25, 06:01:04.451002 | Dec 25, 06:04:06.895182 | **Failed** | Production VM Backup |
| `vm-web` | Dec 25, 02:02:03.122834 | Dec 25, 02:10:09.741210 | Success | Production VM Backup |

### Excluded activity

- **`vm-db` primary:** Started Dec 25 at 18:36:03.513802; state **Working**, no result, finish time, or associated restore point. Excluded because it had not finished.
- **`vm-db` copy:** `Offsite Database Copy` started Dec 25 at 02:12:26.271450 and finished successfully at 02:20:17.323710. Excluded because it was a **copy**, not a primary attempt.
- **`vm-web`:** No additional copy or unfinished primary attempts were returned.

These rates describe returned attempt records, not the number of runs implied by the current schedule.

## 2. Recorded recovery points

All returned restore points fall within the reporting window. Creation time, rather than task finish time, is used for the RPO calculation.

| Workload | Restore-point creation time | Type | Source job | Repository | Repository state |
|---|---|---|---|---|---|
| `vm-db` | Dec 22, 02:08:24.502170 | Full — primary | Production VM Backup | LAB-PRIMARY | **Online** |
| `vm-db` | Dec 23, 02:07:12.412650 | Increment — primary | Production VM Backup | LAB-PRIMARY | **Online** |
| `vm-db` | Dec 25, 02:06:18.865441 | Increment — primary | Production VM Backup | LAB-PRIMARY | **Online** |
| `vm-db` | Dec 25, 02:19:12.164321 | Full — copy | Offsite Database Copy | LAB-OFFSITE | **Offline** |
| `vm-web` | Dec 25, 02:09:40.794018 | Full — primary | Production VM Backup | LAB-PRIMARY | **Online** |

The newest overall `vm-db` point is the offsite copy, but it is excluded from the online-repository RPO comparison because `LAB-OFFSITE` was offline in the repository snapshot.

## 3. Current schedules and retention

These are **current configuration**, not evidence of historical schedules or successful execution.

| Workload | Job | Configuration | Schedule | Retention | Destination |
|---|---|---|---|---|---|
| `vm-db`, `vm-web` | Production VM Backup — primary | Enabled; automatic scheduling enabled | Daily at **02:00 job-local time**, every day | **14 days**; GFS disabled | LAB-PRIMARY |
| `vm-db` only | Offsite Database Copy — copy | Enabled | **Immediate**, Continuous schedule mode | **7 restore points**; GFS disabled | LAB-OFFSITE |

The offsite copy sources `Production VM Backup` and excludes `vm-web`; transaction-log copy is disabled. Neither workload policy reported unresolved job membership.

### Job-level runtime state

- **Production VM Backup:** `Running`, 15% progress; reported `last_result` was `Failed`, with `last_run` on Dec 25 at 18:35:10.473201. Job-level state is separate from individual workload outcomes.
- **Offsite Database Copy:** `Stopped`, with `last_result` `Success` and `last_run` on Dec 25 at 02:12:06.128430. **Stopped does not mean disabled**—the job configuration is enabled.

## 4. Twenty-four-hour RPO comparison

**Test:** Age of the newest recorded restore point on a repository marked **online** in the snapshot, measured at the reporting reference time.  
**24-hour cutoff:** December 25, 2026 at 02:08:00.000000 **+01:00**.

| Workload | Selected restore-point creation time | Selected point | Age at reference time | 24-hour comparison |
|---|---|---|---:|---|
| `vm-db` | Dec 25, 02:06:18.865441 | Increment, Production VM Backup, LAB-PRIMARY | **24h 01m 41.134559s** | **Misses by 1m 41.134559s** |
| `vm-web` | Dec 25, 02:09:40.794018 | Full, Production VM Backup, LAB-PRIMARY | **23h 58m 19.205982s** | **Meets with 1m 40.794018s margin** |

This is a point-in-time recovery-point freshness comparison, not proof that either workload maintained a 24-hour RPO throughout the entire 30-day window.

## 5. Repository snapshot

| Repository | Type | State | Capacity | Used | Free | Utilization |
|---|---|---|---:|---:|---:|---:|
| LAB-PRIMARY | WinLocal | **Online** | 2,048 GB | 720.5 GB | 1,327.5 GB | 35.18% |
| LAB-OFFSITE | S3Compatible | **Offline** | 512 GB | 504 GB | 8 GB | 98.44% |

An online repository and advertised restore operations do **not** prove recoverability. No restore test was performed, and this report does not infer an underlying cause for Veeam’s snapshot-creation error.