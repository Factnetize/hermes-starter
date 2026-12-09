# Cron patterns

Make Hermes scheduled jobs keep running, and find the fix when one does not.

Guides: [Why your Hermes cron jobs fail](https://factnetize.com/2026/10/19/fix-hermes-cron-jobs/) and [Hermes cron not working](https://factnetize.com/2026/11/21/hermes-cron-not-working/).
Tested on: Hermes Agent v0.23.x (messages quoted from the Hermes source on 21 Nov 2026).

Got an error message you cannot place? Paste it into the [Error Finder](https://factnetize.com/hermes-error-finder/) for the meaning and the fix.

## Check that the scheduler runs
1. Run `hermes cron status`.
2. Look for `✓ Gateway is running — cron jobs will fire automatically`.
3. If you see another message, find it in [errors.md](errors.md).
4. Run `hermes cron doctor`. A healthy setup prints `✓ Cron doctor found no issues.`

## Four patterns that keep jobs alive
1. **Unpin agent jobs.** A job pinned to one model fails when that model disappears and never uses your fallback chain.
   ```
   hermes cron edit <job_id> --unpin
   ```
2. **Add a fallback model.**
   ```
   hermes fallback add
   hermes fallback list
   ```
3. **Keep the prompt short and attach a skill.**
   ```
   hermes cron edit <job_id> --prompt "Read ev-benchmark.json. Add today's prices to tracking.json. Reply with the three biggest changes, or [SILENT] if nothing moved more than 2%." --add-skill <name>
   ```
4. **Make script-only jobs use no model.** The script must be in `~/.hermes/scripts/`.
   ```
   hermes cron create "0 6 * * *" --no-agent --script vault-reindex.sh --deliver telegram --name "vault-reindex"
   ```

## Where failures go
A failed run is always delivered, even when the reply contains `[SILENT]`. A silent success sends nothing. Change the target if you do not read it:
```
hermes cron edit <job_id> --deliver <target>
```

## Useful commands
```
hermes cron list
hermes cron run <job_id>
hermes cron incidents
hermes gateway restart
```
