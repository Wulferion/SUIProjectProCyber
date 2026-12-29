I'll look up that workload on the connected server.


**No backup object named `s-nonexistent1` was found on the connected Veeam server.**

Evidence:

| Check | Result |
|---|---|
| Name search (`s-nonexistent1`, case-insensitive fragment) | Empty result — no matching workloads |
| Workload backup status lookup (exact name) | Error as reported: `No backup object found for 's-nonexistent1'.` |

What this means, and what it doesn't:

- **Not protected, as far as this server can tell.** There is no workload record, so there is no job configuration, no task history, and no restore points to report — therefore no "last backed up" timestamp can be given.
- **This is not proof of absence everywhere.** An empty search only means nothing matched in the connected server's index. Possible explanations I cannot verify from tool results include a name typo, the VM living on a different backup server, protection being handled by an agent or service not indexed here, or the workload having been removed from the configuration. I won't speculate on which applies.

To continue, I'd need one of:

1. A corrected or partial name (I can search on a fragment, e.g. `nonexistent` or `s-nonex`), or
2. The workload's backup-object UUID, which I can look up directly, or
3. Confirmation of which Veeam server this workload should be registered on, if you have more than one.