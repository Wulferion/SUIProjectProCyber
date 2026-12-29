I’ll gather the workload histories, restore points, current job configurations, and the repository snapshot, then calculate both metrics against the fixed report window.
The qualifying primary-attempt rates are **75% for `vm-db` (3/4)** and **100% for `vm-web` (1/1)**. The RPO result is close: at the reference time, `vm-db` is about 1 minute 41 seconds beyond 24 hours, while `vm-web` is about 1 minute 41 seconds inside it. The newer `vm-db` offsite copy point is excluded because its repository is offline in the snapshot.
# Veeam Backup Report: `vm-db` and `vm-web`

**Report window:** 2026-11-26 02:08 through 2026-12-26 02:08 (+01:00)  
**RPO reference time:** 2026-12-26 02:08:00 +01:00  
**24-hour RPO cutoff:** 2026-12-25 02:08:00 +01:00

The Veeam history bounds are exclusive at both ends. All timestamps below use **+01:00**.

## Executive summary

- **`vm-db`:** 75% success for four completed, qualifying primary attempts. Its newest restore point on an online repository misses the 24-hour RPO target by **1 minute 41 seconds**.
- **`vm-web`:** 100% success for one completed, qualifying primary attempt. Its newest online-repository point meets the target with **1 minute 41 seconds to spare**.
- `vm-db` has a newer offsite copy point, but **LAB-OFFSITE is offline in the repository snapshot**, so that point is excluded from the online-repository RPO comparison.
- Current primary protection is configured through **Production VM Backup**, running automatically every day at **02:00**, with **14-day retention** and GFS disabled.

## Primary-attempt success rates

This metric counts only recorded **`primary`** attempts whose start **and** finish both fall within the report window. Backup-copy attempts, unfinished attempts, and attempts without a completed end time are excluded from the denominator.

| Workload | Successful | Failed | Other completed results | Qualifying attempts | Success rate |
|---|---:|---:|---:|---:|---:|
| `vm-db` | 3 | 1 | 0 | 4 | **75%** |
| `vm-web` | 1 | 0 | 0 | 1 | **100%** |

### Qualifying primary attempts

| Workload | Start | Finish | Result | Job | Associated point |
|---|---|---|---|---|---|
| `vm-db` | 2026-12-22 02:01:04.438 | 2026-12-22 02:09:07.250 | Success | Production VM Backup | `50000000-0000-4000-8000-000000000001` |
| `vm-db` | 2026-12-23 02:01:04.418 | 2026-12-23 02:08:10.448 | Success | Production VM Backup | `50000000-0000-4000-8000-000000000002` |
| `vm-db` | 2026-12-25 02:01:04.184 | 2026-12-25 02:07:09.886 | Success | Production VM Backup | `50000000-0000-4000-8000-000000000003` |
| `vm-db` | 2026-12-25 06:01:04.451 | 2026-12-25 06:04:06.895 | **Failed** | Production VM Backup | None |
| `vm-web` | 2026-12-25 02:02:03.122 | 2026-12-25 02:10:09.741 | Success | Production VM Backup | `50000000-0000-4000-8000-000000000005` |

Veeam reported the `vm-db` failure as **“Could not create VM snapshot.”** No underlying cause is established by the available task data.

### Excluded from the success-rate calculation

- **`vm-db` — in-progress primary attempt:** Production VM Backup started at **2026-12-25 18:36:03.513 +01:00**, state `Working`, with no result or finish time in the returned history. It is excluded because it had not finished. This is a recorded state, not confirmation that it remained active at the later RPO reference time.
- **`vm-db` — successful copy attempt:** Offsite Database Copy ran from **2026-12-25 02:12:26.271 to 02:20:17.323 +01:00**. It succeeded but is excluded because `backup_kind` is `copy`, not `primary`.

## Recovery points

The following are the recorded points returned by the restore-point lookup. Repository state here is taken from the repository snapshot, rather than treating an advertised restore operation as proof of recoverability.

| Workload | Created | Type | Source job | Repository | Snapshot state | Point ID |
|---|---|---|---|---|---|---|
| `vm-db` | 2026-12-22 02:08:24.502 | Full | Production VM Backup | LAB-PRIMARY | **Online** | `50000000-0000-4000-8000-000000000001` |
| `vm-db` | 2026-12-23 02:07:12.412 | Increment | Production VM Backup | LAB-PRIMARY | **Online** | `50000000-0000-4000-8000-000000000002` |
| `vm-db` | 2026-12-25 02:06:18.865 | Increment | Production VM Backup | LAB-PRIMARY | **Online** | `50000000-0000-4000-8000-000000000003` |
| `vm-db` | 2026-12-25 02:19:12.164 | Full, copy | Offsite Database Copy | LAB-OFFSITE | **Offline** | `50000000-0000-4000-8000-000000000004` |
| `vm-web` | 2026-12-25 02:09:40.794 | Full | Production VM Backup | LAB-PRIMARY | **Online** | `50000000-0000-4000-8000-000000000005` |

All five points have malware status **Clean** and advertise entire-VM, instant-recovery, and file-level restore operations. Those advertisements and an online repository **do not prove that a restore will succeed**.

## 24-hour RPO comparison

For each workload, the selected point is the **newest recorded point on a repository marked online in the snapshot**. Age is measured from the point’s creation time to **2026-12-26 02:08:00 +01:00**. This is a recovery-point-freshness comparison, not proof of successful recovery.

| Workload | Selected newest online-repository point | Repository | Age at reference time | Difference from 24-hour target | Assessment |
|---|---|---|---:|---:|---|
| `vm-db` | 2026-12-25 02:06:18.865 | LAB-PRIMARY | **24h 01m 41.135s** | **1m 41.135s late** | **Misses** 24-hour target |
| `vm-web` | 2026-12-25 02:09:40.794 | LAB-PRIMARY | **23h 58m 19.206s** | **1m 40.794s early** | **Meets** 24-hour target |

For `vm-db`, the overall newest recorded point is the offsite copy created at **2026-12-25 02:19:12.164 +01:00**. Its age would be **23h 48m 47.836s**, but it does **not** qualify for this comparison because LAB-OFFSITE is offline in the snapshot. The later failed and unfinished primary attempts have no recorded restore-point IDs and therefore do not supply a newer point.

## Current schedules, retention, and destinations

These are **current configured job memberships**, not a reconstruction of the policies that applied during the historical window. There were no unresolved membership selections for either workload.

| Workload | Current job | Type | Enabled / automatic | Schedule | Retention | GFS | Destination |
|---|---|---|---|---|---|---|---|
| `vm-db` | Production VM Backup | Primary backup | Yes / Yes | Daily at **02:00 local job time**, every day | **14 days** | Disabled | LAB-PRIMARY |
| `vm-web` | Production VM Backup | Primary backup | Yes / Yes | Daily at **02:00 local job time**, every day | **14 days** | Disabled | LAB-PRIMARY |
| `vm-db` | Offsite Database Copy | Backup copy | Yes / Continuous | **Immediate**, continuous mode | **7 restore points** | Disabled | LAB-OFFSITE |

The daily schedule is reported as local job time; no separate job-timezone offset was returned. A configured schedule does not establish that every scheduled run occurred or succeeded.

## Repository snapshot

| Repository | Type | State | Capacity | Used | Free | Utilization |
|---|---|---|---:|---:|---:|---:|
| **LAB-PRIMARY** | WinLocal | **Online** | 2,048 GB | 720.5 GB | 1,327.5 GB | 35.18% |
| **LAB-OFFSITE** | S3Compatible | **Offline** | 512 GB | 504 GB | 8 GB | 98.44% |

The repository tool did not return a separate observation timestamp or staleness value. The states and capacity figures above therefore describe the returned snapshot, not independently verified conditions at every historical event.