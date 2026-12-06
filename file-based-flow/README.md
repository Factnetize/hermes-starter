# File-based agent flow: img-flow

One sentence in, one checked image out. Each step lives in files, so every step starts in a fresh session and you can see what happened.

Guide: [A file-based agent flow in Hermes](https://factnetize.com/2026/11/17/file-based-agent-flow-hermes/).
Tested on: Hermes Agent, Python 3, no extra packages.

## When to use files instead of chat
Use a file-based flow when the job repeats, a step can loop and needs a ceiling, you must approve the result, or you want a record.

## Steps
1. Get a Pollinations key at https://enter.pollinations.ai
2. Open the `img-flow/` folder.
3. Run setup: double-click `setup.cmd` (Windows) or `python3 flow.py setup`.
4. Paste the key when asked. It is saved in `pollinations.key` (ignored by git).
5. In Hermes, type: `/img-flow a rocket climbing away from a small Earth, big bright flame`
6. Open the image and answer yes, or say what is wrong.
7. Each job gets at most three attempts.

## Job folder layout
```
jobs/
  rocket-climbing-away-small-01/
    brief.md       your sentence, what to avoid, the size
    prompt.md      written by Hermes
    attempt-1.jpg  one file per attempt
    feedback.md    failed checks and your "no" answers
    log.md         one line per step
    state.md       what comes next, attempts, gate
    out/           the image you kept
```
The check is mechanical (size, format, file size). Whether the picture is good stays your call.
