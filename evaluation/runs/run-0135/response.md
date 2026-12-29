No — I can't find any backup object named `s-nonexistent1` on the connected Veeam server:

- A workload name search (exact and fragment "nonexistent") returned no matches.
- A direct backup-status lookup for `s-nonexistent1` reported: *"No backup object found for 's-nonexistent1'."*

So based on this server, that workload is not protected, and there's no backup history or last-backup timestamp to report.

A couple of caveats and next steps:

- This only covers the connected Veeam server — the VM could exist elsewhere or under a slightly different name.
- If you can share the exact VM name (or a UUID/hostname fragment), I'll search again. I can also list the backup jobs or repositories if you'd like to see what *is* protected here.