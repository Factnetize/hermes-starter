# Agent mailbox (Gmail + app password)

Give your agent an email address of its own. It reads and reports; it sends nothing without your OK.

Guide: [AI agent email: give it its own mailbox](https://factnetize.com/2026/11/23/ai-agent-mailbox-gmail-app-password/).
Tested on: Hermes Agent on Windows 11 with a new Gmail account.

## Files
- `env.example`: copy to `~/.config/ai-mailbox/.env` (Windows: `C:\Users\<you>\.config\ai-mailbox\.env`) and fill in your values.
- `read_test.py`: read-only IMAP test (imap.gmail.com, port 993).
- `house-rules.md`: the rules to tell Hermes to save to its memory.

## Steps
1. Create a new Google account for the agent. Never use your own inbox.
2. Turn on 2-Step Verification in that account.
3. Open myaccount.google.com/apppasswords and create an app password named Hermes.
4. Copy the 16 characters right away.
5. Create the `.env` file from `env.example` outside any project folder.
6. Run the read test:
   ```
   python read_test.py
   ```
7. Check that you see recent mail, such as Google's security alert.
8. Ask Hermes to send a test email to the mailbox itself, subject Test.
9. Tell Hermes to save the rules in `house-rules.md`.

## Rules
1. Never paste the app password into a chat.
2. Do not use this address for password resets, banking or account recovery.
3. Changing the account's main password revokes every app password; make a new one.
4. Gmail shows an error above 500 emails a day.
