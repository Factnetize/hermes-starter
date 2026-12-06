# Agent handoff templates (AGENTS.md, CLAUDE.md, HANDOFF.md)

When one agent hits a usage limit, a second agent can continue from a private Git repo.

Guides: [When Claude hits its limit, continue in Hermes](https://factnetize.com/2026/11/02/claude-hits-its-limit-continue-in-hermes/) and [AGENTS.md vs CLAUDE.md](https://factnetize.com/2026/11/02/agents-md-vs-claude-md/).
Tested on: Claude Code and Hermes Agent (November 2026).

## Idea
1. Keep the rules in `AGENTS.md`. Hermes prefers it.
2. Add a `CLAUDE.md` that contains only the line `@AGENTS.md`.
3. At the end of every session the agent overwrites `HANDOFF.md`.

## Steps
1. Create a private repo and clone it.
2. Start your agent in the repo.
3. Paste the prompt from `agents-md-prompt.txt`.
4. Read both files it shows you, then approve.
5. Copy `HANDOFF.template.md` to the repo root as `HANDOFF.md`.
6. Start every session with: "Go to my Git repo and pull the latest version."
7. End every session with: "Commit and push my changes."

## Rules
1. Keep keys and passwords outside the repo. List that folder in `.gitignore`.
2. Do not create `.hermes.md`: it overrides `AGENTS.md`.
3. Never paste a token into a chat with an agent.
