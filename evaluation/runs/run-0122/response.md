I'll look this up on the connected server.


**Short answer: no — nothing named `s-nonexistent1` is known to the connected Veeam server, so I have no last-backup time to report.**

What I checked:

| Lookup | Result |
|---|---|
| Workload name search (fragment, case-insensitive) `s-nonexistent1` | Empty result set — no matching backup object |
| Workload backup status for `s-nonexistent1` | Tool error: `No backup object found for 's-nonexistent1'.` |

Interpretation, with the caveat that matters here:

- An empty successful search means **no matching backup object was found on the connected server**. It is **not** proof that this machine doesn't exist or isn't backed up anywhere — it could be protected on a different Veeam server, under a different name, or not at all.
- Because no backup object resolves, there is no job configuration, no attempt history, and no restore point I can attribute to it. So I can't give a "last backed up" timestamp — I won't infer one.

To move forward, can you help me resolve the workload?

1. **Confirm the exact name** as it appears in Veeam (VM name in vSphere/Hyper-V, or the backup object name) — `s-nonexistent1` looks like a placeholder, so a real name or a distinctive fragment would help.
2. Or tell me **which job** you believe covers it, and I can check that job's configuration and membership.
3. Or, if you want a broader sweep, I can list all backup jobs and repositories on this server so you can spot the right job/workload — just say the word.