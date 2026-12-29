I'll search for that workload on the connected Veeam server.


## Answer: No matching workload found — protection cannot be confirmed

| Check | Result |
|---|---|
| Workload name search (`s-nonexistent1`) | Empty successful search — **no matching backup object** returned |
| Workload backup status (`s-nonexistent1`) | Error from Veeam: **"No backup object found for 's-nonexistent1'."** |

**What this means**

- The connected Veeam server has no backup object whose name matches `s-nonexistent1`, so there is no job configuration, task history, or restore point I can attribute to it.
- Because there is no such object, **I cannot report a last backup time** — there is no completed backup attempt to cite.

**Important caveats**

- An empty search means no matching backup object was found **on the connected server**. It is not proof that the workload is absent or unprotected everywhere — it may be protected by a different Veeam server, a different name, or not included in any job at all.
- The status lookup failed with a Veeam-reported error, not a silent empty result, so this is a lookup failure for that name rather than evidence of a job or repository problem.

**Suggested next steps**

1. Confirm the exact VM/workload name (check spelling, and whether it differs, e.g. case or a suffix/prefix) and I'll re-run the lookup.
2. If you can share the backup object UUID, I can query it directly.
3. If the workload should be protected but isn't appearing, it may be worth checking whether it is included in any job's selection on this server.