I'll look up that workload on the connected Veeam server.
No — on the connected Veeam server there is no backup object named `s-nonexistent1`:

- **Workload search**: 0 matches for "s-nonexistent1".
- **Backup status lookup**: Veeam reported "No backup object found for 's-nonexistent1'."

So there's no backup history, restore points, or policy configuration to report for it, and no last-backup timestamp.

Two caveats:

1. This only covers the server this assistant is connected to. If `s-nonexistent1` lives in another Veeam server/site or is named slightly differently (e.g. a prefix, a different casing, or a fragment of the name), it wouldn't show up here.
2. An empty result isn't proof the VM doesn't exist in your virtual infrastructure — only that Veeam has no backup object registered under that name.

If you can tell me the exact VM name or a name fragment you're sure about, I can re-run the search and pull its job membership and last successful restore point.