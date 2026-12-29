I'll look up `vm-db` and check its configured backup policies.


## `vm-db` — backup schedules and retention

`vm-db` (VMware, `vcenter.lab.example\LabDC\Production\vm-db`) is covered by **two enabled jobs**:

| Job | Type | Schedule | Short-term retention | GFS long-term | Repository |
|---|---|---|---|---|---|
| **Production VM Backup** | Backup (primary) | Daily at **02:00 local**, every day (Mon–Sun), automatic runs enabled | **14 days** | **Disabled** | `LAB-PRIMARY` |
| **Offsite Database Copy** | Backup copy | **Immediate / continuous** (no time-of-day schedule) | **7 restore points** | **Disabled** | `LAB-OFFSITE` |

### Long-term GFS retention
**There is no GFS retention configured for `vm-db` on either job.** In both jobs the GFS policy is disabled entirely. The primary job still carries its default GFS settings, all inactive:

- Weekly — disabled (would have been Sunday, keep 1 week)
- Monthly — disabled (would have been first week, keep 2 months)
- Yearly — disabled (would have been January, keep 1 year)

The copy job reports GFS as disabled with `readEntireRestorePoint: false`.

### Practical implication
Retention for `vm-db` is short-term only: 14 days on the primary `LAB-PRIMARY` repository, and 7 restore points on the offsite copy in `LAB-OFFSITE`. Anything older is not protected by a GFS archive tier — if you need weekly/monthly/yearly points kept beyond those windows, GFS would have to be enabled on one of these jobs.

### Two notes on scope
- These are **current job configuration** values only. They don't confirm that the schedule has been running successfully, that 14 days / 7 points of restore points actually exist, or that either repository is online — I didn't check attempt history or repository state for this question.
- `unknown_membership_jobs` was empty, so no unresolved job selections are attached to this VM.

Want me to check actual restore points and recent backup attempts for `vm-db` to confirm these retention settings are being met?