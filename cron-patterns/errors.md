# Hermes cron messages and fixes

Messages are quoted from the Hermes source (21 Nov 2026). Full explanation: [Hermes cron not working](https://factnetize.com/2026/11/21/hermes-cron-not-working/).

## The job never fires
| Message | What it means | Fix |
|---|---|---|
| `✗ No scheduler is serving profile 'default' — its cron jobs will NOT fire` | No gateway is ticking this profile | `hermes gateway start`; once: `hermes gateway install` |
| `⚠ Next run <time> is OVERDUE — passed <N>h ago…` | Scheduler stopped ticking (15 minutes or more) | `hermes gateway restart`, or `hermes cron run <job_id>` |
| `⚠ Gateway is running but the cron ticker has not reported a heartbeat.` | Gateway up, ticker not reported | Wait about 60 s; if it never appears: `hermes gateway restart` |
| `⚠ Gateway is running but the cron ticker looks STALLED…` | Ticker quiet | `hermes gateway restart` |
| `⚠ Gateway is running STALE code — its cron ticker yields every tick and fires NOTHING.` | Code changed under a running gateway after `hermes update` | `hermes gateway restart` |
| `⚠ Gateway and cron ticker are running, but no tick has succeeded` | Every tick fails; next line shows the error | Permission denied: give `jobs.json` back to the gateway user. File-descriptor error: restart the gateway |
| `⚠ Cron store is NOT writable — scheduled jobs are being skipped` | Cannot write to `~/.hermes/cron/` | Free disk space, remount read-write or fix permissions. No restart needed |

## Blocked before the model
`blocked_config`: a provider key, skill, delivery target or MCP server the job names is missing. No model is called, no tokens are spent.
1. Read the alert for the missing piece.
2. Add it.
3. Run `hermes cron run <job_id>`.

## The job ran, nothing arrived
| Message | Fix |
|---|---|
| `⚠ The result was not delivered: <reason>` | Check the reason, then `hermes cron edit <job_id> --deliver <target>` |
| `⚠ missed scheduled fire at <time>: … The messaging gateway was unreachable.` | `hermes gateway restart`, then `hermes cron run <job_id>` |
| `⚠ Last failure at <time>: <reason> — recovered since` | Nothing to fix |
