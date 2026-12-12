# Hermes starter

Tested commands, configs and checklists for running Hermes Agent, collected from the Factnetize guides. Every folder has its own README with numbered steps and a link to the full article.

Not affiliated with Nous Research.

**New: [Error Finder](https://factnetize.com/hermes-error-finder/)**: paste a Hermes error message and get what it means and the fix.

| Folder | What it gives you | Guide |
|---|---|---|
| `error-finder/` | Paste an error message, get its meaning and fix (every message from our guides and the Hermes source) | [Open it online](https://factnetize.com/hermes-error-finder/) |
| `cron-patterns/` | Scheduled jobs that keep running, plus every cron message and its fix | [Hermes cron not working](https://factnetize.com/2026/11/21/hermes-cron-not-working/), [Why your cron jobs fail](https://factnetize.com/2026/10/19/fix-hermes-cron-jobs/) |
| `selftest/` | A daily health check for your setup: config, URLs, ports, cron failures; silent when green | guide follows |
| `telegram-gateway/` | Telegram setup and every Telegram error and its fix | [Telegram setup](https://factnetize.com/2026/09/15/set-up-the-hermes-telegram-gateway/), [Telegram not working](https://factnetize.com/2026/11/15/hermes-telegram-not-working-fix/) |
| `security-local-mode/` | Five-check security script for local mode | [Secure Hermes local mode](https://factnetize.com/2026/10/26/hermes-local-mode-security/) |
| `vps-hardening/` | SSH, firewall, fail2ban and DNS configs for a Hermes server | [Hermes on a VPS](https://factnetize.com/2026/11/24/hermes-agent-vps-setup-ubuntu-24-04/) |
| `backup-to-github/` | Nightly backup script that refuses to push secrets | [Backup to GitHub](https://factnetize.com/2026/11/24/hermes-agent-backup-github/) |
| `web-search-config/` | See where your searches go and stop the silent rotation | [Web search privacy](https://factnetize.com/2026/11/18/hermes-web-search-privacy/) |
| `agent-mailbox/` | A Gmail mailbox for your agent that only reads and reports | [Agent mailbox](https://factnetize.com/2026/11/23/ai-agent-mailbox-gmail-app-password/) |
| `handoff-templates/` | AGENTS.md, CLAUDE.md and HANDOFF.md for agent handoff | [AGENTS.md vs CLAUDE.md](https://factnetize.com/2026/11/02/agents-md-vs-claude-md/) |
| `file-based-flow/` | img-flow: a file-based image flow with a ceiling and a yes/no gate | [File-based agent flow](https://factnetize.com/2026/11/17/file-based-agent-flow-hermes/) |
| `checklists/` | One monthly health checklist for all of the above | all guides |

## Troubleshooting
An error message you cannot place? Paste it into the [Error Finder](https://factnetize.com/hermes-error-finder/): it gives the meaning and the fix for every message in our guides and the Hermes source.

## How to use it
1. Install Hermes Agent.
2. Clone this repo.
3. Open the folder you need.
4. Follow the README in that folder, one step at a time.

## Versions
The commands were written against Hermes Agent v0.23.x (November 2026). On 11 December 2026 every command name in this repo was checked against the Hermes Agent 1.0.0 source, and they still exist. Each folder notes the version it was tested on. Open an issue if something changed in a newer release.

## Contributing
Issues and pull requests are welcome. Say which Hermes version and operating system you tested on.

## License
MIT
