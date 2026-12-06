# Hermes Telegram messages and fixes

Quoted from the Hermes source (15 Nov 2026). Full explanation: [Hermes Telegram not working](https://factnetize.com/2026/11/15/hermes-telegram-not-working-fix/). Hermes checks four things in order and stops at the first that fails. Click Test on the Messaging → Telegram page, or run `hermes logs gateway`.

| # | Message | Fix |
|---|---|---|
| – | Bot says nothing at all | `hermes gateway status`; then Test on the Messaging page |
| 1 | `Telegram is disabled. Enable it, then restart the gateway.` | Switch Telegram on, then `hermes gateway restart` |
| 1 | `No messaging platforms enabled.` | Switch Telegram on, restart the gateway |
| 2 | `Missing required setup` / `Platform setup is incomplete.` | Enter the token (`TELEGRAM_BOT_TOKEN`) or run `hermes gateway setup` |
| 3 | `Gateway is not running. Restart the gateway to connect this platform.` | `hermes gateway status`, `hermes gateway start`, once `hermes gateway install` |
| 4 | `Telegram bot token rejected` | `/revoke` then `/token` to @BotFather; `hermes gateway setup` with the new token; `hermes gateway restart` |
| 4 | `Telegram polling could not recover after 5 retries (200s total wait)` | Another session polls the same token. Hermes retries; an old session of yours clears by itself |
| 4 | `telegram bot token is in use elsewhere` | Stop the other poller (another PC or a leftover gateway); one bot per Hermes; `hermes gateway restart` |
| 4 | `Telegram startup failed` / `Telegram reconnect task wedged` | Retryable; check your internet connection |
| – | `Setup looks complete, but the gateway has not reported a connection yet. Restart the gateway.` | `hermes gateway restart`, click Test again |
| auth | `Telegram is connected, but no users are authorized yet` | Add your user ID with `hermes gateway setup`, or `hermes pairing approve telegram <code>` (a code expires after one hour) |
| auth | `Gateway is open: GATEWAY_ALLOW_ALL_USERS is set.` | Anyone can use your agent. Remove it and set `TELEGRAM_ALLOWED_USERS` |
