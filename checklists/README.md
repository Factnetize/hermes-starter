# Hermes health checklist

One list that gathers the "check that it works" steps of the other folders. Run it after an update and once a month.

Each step is one action. Fix with the folder named in brackets.

## Gateway and cron
1. Run `hermes gateway status`.
2. Run `hermes cron status` and look for `✓ Gateway is running — cron jobs will fire automatically`. (cron-patterns)
3. Run `hermes cron doctor` and look for `✓ Cron doctor found no issues.` (cron-patterns)
4. Run `hermes cron list` and read the lines under each job. (cron-patterns)

## Telegram
5. Send your bot a message. (telegram-gateway)
6. If it is silent, click Test on Messaging → Telegram, or run `hermes logs gateway`. (telegram-gateway)

## Safety
7. Run `powershell -ExecutionPolicy Bypass -File .\security-local-mode\check-security.ps1` (Windows) or `bash security-local-mode/check-security.sh`. (security-local-mode)
8. Open any folder you did not create and read its `AGENTS.md` and `CLAUDE.md` before starting Hermes there. (security-local-mode)

## Search privacy
9. Run `hermes config get web.keyless_fallback`. (web-search-config)

## Backup
10. Open the newest commit in your backup repo and compare it with the server. (backup-to-github)

## Server
11. From your PC, check that `ssh root@YOUR_SERVER_IP` fails with `Permission denied (publickey)`. (vps-hardening)
12. On the server run `fail2ban-client status sshd`. (vps-hardening)
