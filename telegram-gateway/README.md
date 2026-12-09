# Telegram gateway

Put your Hermes agent on your phone with a private Telegram bot.

Guides: [Hermes Telegram setup](https://factnetize.com/2026/09/15/set-up-the-hermes-telegram-gateway/) and [Hermes Telegram not working](https://factnetize.com/2026/11/15/hermes-telegram-not-working-fix/).
Tested on: Hermes Agent v0.23.x.

Got an error message you cannot place? Paste it into the [Error Finder](https://factnetize.com/hermes-error-finder/) for the meaning and the fix.

## Fast route
1. Open Messaging → Telegram in Hermes Desktop.
2. Click Create with QR.
3. Scan the code with your phone.
4. Continue at "Keep the gateway running" below when the card shows Connected.

## Manual route
1. Open Telegram and search for @BotFather.
2. Send `/newbot`.
3. Choose a display name.
4. Choose a unique username that ends in `bot`.
5. Copy the API token. Keep it secret; revoke it with `/revoke` if it leaks.
6. Message @userinfobot to get your numeric user ID.
7. Run the wizard:
   ```
   hermes gateway setup
   ```
8. Select Telegram.
9. Paste the token.
10. Enter your user ID.

## Keep the gateway running
A gateway started in a terminal stops when the window closes. Install it:
```
hermes gateway install
```
On Windows this creates a Scheduled Task named `Hermes_Gateway` that starts at login (no admin rights needed).
```
hermes gateway status
schtasks /query /tn Hermes_Gateway
```

## Rules
1. Only your numeric user ID gets access. Never set `GATEWAY_ALLOW_ALL_USERS`.
2. One bot token can be polled by one Hermes at a time. Use a second bot for a second machine.
3. A silent bot: check that the gateway runs first.

If something fails, open [errors.md](errors.md).
