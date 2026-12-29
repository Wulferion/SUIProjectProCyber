No — I could not find any backup object named `s-nonexistent1` on the connected Veeam server.

- A workload search for `s-nonexistent1` returned no matches.
- A direct backup-status lookup returned: *"No backup object found for 's-nonexistent1'."*

Because there is no matching backup object, there is no backup history or last-backup timestamp to report for it.

A couple of caveats worth noting:

1. **This only covers the connected server.** An empty result means no matching object was found *here* — it isn't proof the workload doesn't exist or isn't protected somewhere else (another Veeam server/backup infrastructure).
2. **It may be a naming mismatch.** If the VM exists under a slightly different name (e.g., a different prefix, suffix, or casing variant), let me know the correct or approximate name and I can search again — fragment matching works for discovery.

Would you like me to try a partial-name search, or check a specific VM you believe should be protected?