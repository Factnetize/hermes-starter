# Security checks for Hermes local mode

Five read-only checks for Hermes Agent on Windows (PowerShell) and Linux/macOS. The script changes nothing.

Guide: [Secure Hermes Agent local mode in 10 minutes](https://factnetize.com/2026/10/26/hermes-local-mode-security/).
Tested on: Hermes Agent v0.23.x. The script is a draft and still has to be run on a clean Windows install.

## Use it
1. Open PowerShell (Windows) or a terminal (Linux/macOS).
2. On Windows, run the script like this:
   ```
   powershell -ExecutionPolicy Bypass -File .\check-security.ps1
   ```
   On Linux/macOS: `bash check-security.sh`.
   Windows blocks scripts by default ("running scripts is disabled on this system"). `-ExecutionPolicy Bypass` lifts that for this one run only. It changes no setting and no other script is affected. The script only reads; open it in a text editor first if you want to check that.
3. Read the five lines. A line that says `CHECK` needs a look.
4. Fix it with the matching command below. Type the fix yourself, so the agent never changes its own safety settings.

## The five checks
| # | Check | Safe answer | Fix |
|---|---|---|---|
| 1 | `approvals.mode` | `smart` or `manual` | `hermes config set approvals.mode smart` |
| 2 | `approvals.cron_mode`, `single_query_mode`, `unattended_mode` | `deny` three times | `hermes config set approvals.cron_mode deny` (same for the other two) |
| 3 | YOLO mode and `command_allowlist` | YOLO off; allowlist empty or only commands you know | Switch YOLO off; `hermes config edit` and delete lines you no longer want |
| 4 | `HERMES_WRITE_SAFE_ROOT` | Your project folder plus the Hermes folder | `hermes config set HERMES_WRITE_SAFE_ROOT "C:\Users\<you>\projects\my-project;C:\Users\<you>\AppData\Local\hermes"` |
| 5 | `*_ALLOWED_USERS` and `GATEWAY_ALLOW_ALL_USERS` | Only your own user ID; no `GATEWAY_ALLOW_ALL_USERS=true` | `hermes config set TELEGRAM_ALLOWED_USERS 123456789` then `hermes gateway restart` |

On Linux/macOS the Hermes folder is `~/.hermes/` and folders in the write limit are separated by a colon:
```
hermes config set HERMES_WRITE_SAFE_ROOT "$HOME/projects/my-project:$HOME/.hermes"
```

## What `CHECK (not set)` for HERMES_WRITE_SAFE_ROOT means
This is the most common result. It is not a broken install: it means no write limit is set, so Hermes' file tools may write anywhere your Windows account can.
1. Pick the folder your projects live in, or one project folder.
2. Run the fix from the table in check 4 with your own folder, followed by `;` and the Hermes folder (`%LOCALAPPDATA%\hermes`). Without the Hermes folder, Hermes can no longer save its own scheduled jobs and skills.
3. Restart Hermes.
4. Run the script again. Line 4 should now say OK.
The limit guards the file tools only. Shell commands are still covered by the approvals in checks 1 and 2.

## Where this stops
These settings catch an agent that makes a mistake. They do not sandbox a hostile agent. For files or web pages you do not trust, run the whole agent in Docker.

## One habit
Before you start Hermes in a folder you did not create, open `.hermes.md`, `HERMES.md`, `AGENTS.md`, `AGENTS.override.md`, `CLAUDE.md`, `.cursorrules` and `.cursor\rules\` if they exist.
