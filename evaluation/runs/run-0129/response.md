I found **no matching workload or backup object named `s-nonexistent1`** on the connected Veeam server.

- **Protection:** I can’t confirm that it is protected by Veeam.
- **Last backup:** No backup history or last-backup timestamp is available for that name.

This empty search does **not** prove the system is absent everywhere—it could use a different workload name or be managed by another Veeam server. If it has an alternate hostname or a backup-object UUID, I can check that.