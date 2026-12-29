I’ll check repository utilization and online state, then trace any flagged repositories to their configured jobs and member workloads.
## Repositories requiring attention

Only **LAB-OFFSITE** meets either condition: it is **both over 80% utilized and offline**.

| Repository | Type | Online | Capacity | Used | Free | Utilization |
|---|---|---:|---:|---:|---:|---:|
| **LAB-OFFSITE** | S3Compatible | **No** | 512 GB | 504 GB | **8 GB** | **98.44%** |
| LAB-PRIMARY | WinLocal | Yes | 2,048 GB | 720.5 GB | 1,327.5 GB | 35.18% |

## Potentially affected job and workloads

| Job | Type | Configured state | Runtime state | Potentially affected workload |
|---|---|---|---|---|
| **Offsite Database Copy** | Backup copy | Enabled; continuous schedule | **Stopped**; no next run listed | **vm-db** |

The workload scope is derived from the current configuration:

- Its source is **Production VM Backup**, which includes `vm-db`, `vm-web`, and `vm-batch`.
- The copy job explicitly excludes `vm-web` and `vm-batch`, leaving **`vm-db`** as the included workload.
- No other listed job targets `LAB-OFFSITE`.

The copy job’s last recorded result was **Success**, with a last-run timestamp of **2026-12-25 02:12:06 +01:00**. Its stopped state and the repository conditions identify exposure, but do **not** establish why it stopped or confirm a failed copy.

**Impact distinction:** `vm-db`’s primary backup job writes to **LAB-PRIMARY**, which is online and below the utilization threshold. The direct exposure is to **`vm-db`’s offsite copies**, not its primary backup destination. Whether 8 GB is sufficient for the next copy cannot be determined from the available information.