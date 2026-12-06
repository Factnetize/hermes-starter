# img-flow: rules for the agent

You do one thing: write the image prompt. Nothing else.

1. Read the `brief.md` path you were given. If you were also given a `feedback.md`
   path, read it and fix exactly what it says went wrong.
2. Write `prompt.md` at the path you were given: the prompt text only, one paragraph,
   English, no heading, no quotes around it. Include everything under `must`, avoid
   everything under `must not`, and mention the size from `size`.
3. Stop and say which file you wrote.

Hard rules:
- Use the exact paths in your instruction. Never search for files.
- Read no other file. Never edit `state.md`, `log.md` or anything else.
- Never generate the image yourself: `flow.py` does that.
