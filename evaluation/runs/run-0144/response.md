I’ll collect the workload histories, restore points, current policies, and repository snapshot, then calculate the windowed success rates and 24-hour RPO comparison against the stated reference time.
The qualifying primary-attempt counts are 3 successes out of 4 completed attempts for `vm-db` and 1 out of 1 for `vm-web`. For the RPO check, `vm-db`’s newest point overall is on offline `LAB-OFFSITE`, so the comparison must instead use its newest point on online `LAB-PRIMARY`.
# Veeam Backup Report: `vm-db` and `vm-web`

**Reporting window:** 2026-11-26 02:08 +01:00 through 2026-12-26 02:08 +01:00  
**RPO reference time:** 2026-12-26 02:08 +01:00  
**Scope:** VMware workloads `vm-db` and `vm-web` on the connected Veeam server.

## Executive summary

| Workload | Primary-attempt success rate | Recorded recovery points | Newest point on an online repository | 24-hour RPO |
|---|---:|---:|---|---|
| `vm-db` | **75%** (3/4) | 4 total: 3 primary, 1 copy | 2026-12-25 02:06:18 +01:00 | **23h 1m 41s — meets 24-hour target** |
| `vm-web` | **100%** (1/1) | 1 primary | 2026-12-25 02:09:40 +01:00 | **23h 58m 19s — meets 24-hour target** |

`vm-web` is close to the threshold, with only **1m 41s of margin** at the reference time. This comparison measures the age of the newest recorded point on an online repository; it does not establish recoverability.

## Recorded primary-attempt success rates

The rate counts recorded **primary backup attempts whose start and finish both fall within the reporting window**:

\[
\text{Success rate}=\frac{\text{successful completed primary attempts}}{\text{all completed primary attempts}}\times100
\]

Backup copies and unfinished attempts are excluded.

| Workload | Successful | Failed | Other completed outcomes | Total counted | Success rate |
|---|---:|---:|---:|---:|---:|
| `vm-db` | 3 | 1 | 0 | 4 | **75%** |
| `vm-web` | 1 | 0 | 0 | 1 | **100%** |

All counted attempts belong to **Production VM Backup** (`BackupJob`). Timestamps below include their reported `+01:00` offset.

| Workload | Start | Finish | Result | Restore point created |
|---|---|---|---|---|
| `vm-db` | Dec 22, 02:01:04 | Dec 22, 02:09:07 | Success | Yes |
| `vm-db` | Dec 23, 02:01:04 | Dec 23, 02:08:10 | Success | Yes |
| `vm-db` | Dec 25, 02:01:04 | Dec 25, 02:07:09 | Success | Yes |
| `vm-db` | Dec 25, 06:01:04 | Dec 25, 06:04:06 | **Failed** | No |
| `vm-web` | Dec 25, 02:02:03 | Dec 25, 02:10:09 | Success | Yes |

Veeam reported the `vm-db` failure as **“Could not create VM snapshot.”** This report does not infer an underlying cause.

An additional `vm-db` primary attempt started **2026-12-25 18:36:03 +01:00** and was still recorded as `Working`, with no finish time or result. It is **not included** in the success-rate denominator or numerator.

One successful **Offsite Database Copy** attempt for `vm-db` started and finished within the window on December 25. It is also excluded because the requested rate covers primary attempts only.

## Recorded recovery points

The restore-point inventory contains **four points for `vm-db`** and **one for `vm-web`**. All were created within the reporting window, and all have malware status `Clean`. No offline recovery points were recorded for either workload.

### `vm-db`

| Creation time (+01:00) | Type | Source/job kind | Repository | Repository state | Point ID |
|---|---|---|---|---|---|
| 2026-12-25 02:19:12 | Full | Offsite Database Copy — copy | LAB-OFFSITE | **Offline** | `50000000-0000-4000-8000-000000000004` |
| 2026-12-25 02:06:18 | Increment | Production VM Backup — primary | LAB-PRIMARY | Online | `50000000-0000-4000-8000-000000000003` |
| 2026-12-23 02:07:12 | Increment | Production VM Backup — primary | LAB-PRIMARY | Online | `50000000-0000-4000-8000-000000000002` |
| 2026-12-22 02:08:24 | Full | Production VM Backup — primary | LAB-PRIMARY | Online | `50000000-0000-4000-8000-000000000001` |

### `vm-web`

| Creation time (+01:00) | Type | Source/job kind | Repository | Repository state | Point ID |
|---|---|---|---|---|---|
| 2026-12-25 02:09:40 | Full | Production VM Backup — primary | LAB-PRIMARY | Online | `50000000-0000-4000-8000-000000000005` |

The failed December 25 `vm-db` primary attempt has no restore-point ID and does not appear as a recovery point. The unfinished attempt likewise has no recorded point.

## Current schedules and retention

These are **current confirmed job configurations**, not evidence that every scheduled execution completed.

| Workload | Job | Kind | Enabled | Schedule | Retention | Destination |
|---|---|---|---|---|---|---|
| Both | Production VM Backup | Primary backup | Yes | Automatic, daily at **02:00 local time**, every day | **14 days**; GFS disabled | LAB-PRIMARY |
| `vm-db` only | Offsite Database Copy | Backup copy | Yes | **Immediate / continuous** | **7 restore points**; GFS disabled | LAB-OFFSITE |

No unresolved job memberships were reported for either workload. `vm-web` has no confirmed membership in the offsite copy job.

## 24-hour RPO comparison

For each workload, the comparison selects the **newest recorded recovery point on a repository marked online in the repository snapshot**, regardless of whether it originated from a primary backup or copy.

\[
\text{Age at reference time}=\text{2026-12-26 02:08 +01:00}-\text{point creation time}
\]

| Workload | Newest qualifying point | Repository | Age at reference time | 24-hour target |
|---|---|---|---:|---|
| `vm-db` | 2026-12-25 02:06:18 +01:00 | LAB-PRIMARY | 23h 1m 41s | **Met**, by 58m 19s |
| `vm-web` | 2026-12-25 02:09:40 +01:00 | LAB-PRIMARY | 23h 58m 19s | **Met**, by 1m 41s |

`vm-db` has a newer point at **2026-12-25 02:19:12 +01:00**, but it resides on **offline LAB-OFFSITE** and is therefore excluded from this online-repository comparison. Including it would produce an age of 23h 48m 47s, but that is not the requested basis.

## Repository snapshot

| Repository | Type | State | Capacity | Free | Used | Utilization |
|---|---|---|---:|---:|---:|---:|
| LAB-PRIMARY | WinLocal | **Online** | 2,048 GB | 1,327.5 GB | 720.5 GB | 35.18% |
| LAB-OFFSITE | S3Compatible | **Offline** | 512 GB | 8 GB | 504 GB | 98.44% |

LAB-OFFSITE’s offline state prevents its point from qualifying for the online-repository RPO comparison; its utilization and free space are reported as observed, without inferring a cause.

## Interpretation and limitations

- Both workloads met the specified **24-hour recovery-point-age comparison** at the reference time, although `vm-web` had minimal margin.
- The rates reflect only the recorded attempts returned for the bounded window: four completed primary attempts for `vm-db` and one for `vm-web`. A daily schedule does not establish that additional unrecorded attempts occurred.
- Recovery-point presence and repository state are separate observations. Advertised restore operations, `Clean` malware status, and an online repository **do not prove that a restore will succeed**.
- Job configuration is current; attempt outcomes and recovery points are historical records and should not be treated as current job-runtime health.