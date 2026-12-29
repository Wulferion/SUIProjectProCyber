I'll look up that workload on the connected server.


The name search returned nothing. Let me confirm with the direct workload lookups before concluding.


**No — nothing named `s-nonexistent1` exists as a backup object on this connected Veeam server**, so there is no backup record to report a last-backup time from.

What I checked:

| Lookup | Result |
|---|---|
| Name search (case-insensitive, name fragment) | Empty result set — no matching workload |
| Workload backup status (exact name) | Error: `No backup object found for 's-nonexistent1'.` |
| Restore points (exact name) | Error: `No backup object found for 's-nonexistent1'.` |

**Last backed up:** cannot be determined — there is no backup object for this name, so there are no backup attempts or restore points to timestamp.

A note on how far this goes: an empty successful search and these "no backup object found" errors mean no matching object exists on the server I'm connected to. That is not proof the machine is unprotected everywhere — it could be spelled differently (e.g. a different suffix or prefix), live on a different Veeam server, or be protected by a job whose selection hasn't resolved into a backup object yet. I haven't checked job selections for unresolved entries.

If you can share a partial name (for example `nonexistent` or `-nonexistent1`) or the surrounding naming convention, I can run a fragment search to see whether a similarly named workload is protected.