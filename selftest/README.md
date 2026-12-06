# Selftest

A daily health check for your Hermes setup. It uses no AI and no tokens, stays silent when all is well, and sends one short message when something is broken.

Guide: [factnetize.com](https://factnetize.com/) (link to the matching article follows once published).
Tested on: Python 3.9+ on Windows (a real Hermes install) and Linux (fake folder). Output hides your home folder and user name.

## What it checks
Built in, no setup needed:
1. The Hermes folder exists and `config.yaml` can be read.
2. The internet connection works.
3. The gateway process from `gateway.pid` is still running.
4. No cron job failed since the last run.

Optional extras in `selftest.config.yaml`: Hermes config values that must match, URLs, local service ports and commands that must exit 0.

It runs at most once per day, and not in the first minutes after boot.

## Try it
1. Run one command in this folder: `uv run --with pyyaml selftest.py --verbose` (or `pip install pyyaml` and `python selftest.py --verbose`).
2. Read the list: `OK` or `FAIL` per check.
3. The first run creates `selftest.config.yaml` next to the script. Edit it only if you want extra checks.

## Run it daily
1. Put `selftest.py` in `~/.hermes/scripts/`.
2. Create the job, every 30 minutes, no model:
   ```
   hermes cron create "*/30 * * * *" --no-agent --script selftest.py --deliver telegram --name "Selftest"
   ```

## Notes
- It reads no secrets and no `.env`. Keep tokens out of the config file.
- `--force` ignores the once-a-day gate and does not change the state file.
- Extra checks are a URL, port or command entry in the config. No code change needed.
