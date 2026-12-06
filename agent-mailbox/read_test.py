# Read-only test: lists sender, subject and date of the last 10 emails in the agent mailbox.
# Run: python read_test.py   (reads ~/.config/ai-mailbox/.env, never prints the password)
import imaplib, email
from email.header import decode_header, make_header
from pathlib import Path

env = Path.home() / ".config" / "ai-mailbox" / ".env"
cfg = {}
for line in env.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip().replace(" ", "")

dec = lambda v: str(make_header(decode_header(v or "")))
with imaplib.IMAP4_SSL("imap.gmail.com", 993) as m:
    m.login(cfg["MAIL_ADDRESS"], cfg["MAIL_APP_PASSWORD"])
    m.select("INBOX", readonly=True)
    _, data = m.search(None, "ALL")
    for i in reversed(data[0].split()[-10:]):
        _, msg = m.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
        h = email.message_from_bytes(msg[0][1])
        print(dec(h["Date"]), "|", dec(h["From"]), "|", dec(h["Subject"]))
