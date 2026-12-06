# Nightly backup of ~/.hermes to a private GitHub repo

The script backs up the agent's "brain" (config, skills, memory, sessions) and refuses to push when it finds one of your real secret values in any file.

Guide: [Hermes Agent backup to GitHub, without leaking secrets](https://factnetize.com/2026/11/24/hermes-agent-backup-github/).
Tested on: Hermes Agent v0.23.0 on Ubuntu 24.04 (one real server). A restore has not been tested yet; do that on a spare machine before you rely on it.

`hermes backup` makes one zip that includes `.env` and `auth.json`. Keep that zip offline. This script is for the automatic, off-server copy in Git, without secrets.

## Files
- `hermes-brain-backup`: the script (bash, needs `git` and `python3`).
- `gitignore.example`: copy to `~/.hermes/.gitignore`. File names are from v0.23.0; check yours with a dry run.

## Steps
1. Create an empty private repository on GitHub.
2. On the server, create a deploy key (works for this repo only):
   ```
   ssh-keygen -t ed25519 -N "" -C "hermes-brain deploy key" -f ~/.ssh/hermes-brain_ed25519
   cat ~/.ssh/hermes-brain_ed25519.pub
   ```
3. Add the public key in the repo under Settings → Deploy keys and tick Allow write access.
4. Pin GitHub's host key from its TLS-served API:
   ```
   curl -s https://api.github.com/meta | python3 -c "import json,sys; [print('github.com', k) for k in json.load(sys.stdin)['ssh_keys']]" >> ~/.ssh/known_hosts
   ```
5. Add this to `~/.ssh/config`:
   ```
   Host github-hermes-brain
       HostName github.com
       User git
       IdentityFile ~/.ssh/hermes-brain_ed25519
       IdentitiesOnly yes
       StrictHostKeyChecking yes
   ```
6. Turn `~/.hermes` into a git repository:
   ```
   cd ~/.hermes
   git init -b main
   git remote add origin git@github-hermes-brain:YOUR_GITHUB_USER/hermes-brain.git
   git config user.name "hermes-backup"
   git config user.email "hermes-backup@localhost"
   ```
7. Copy `gitignore.example` to `~/.hermes/.gitignore`.
8. Install the script:
   ```
   mkdir -p ~/.local/bin
   cp hermes-brain-backup ~/.local/bin/hermes-brain-backup
   chmod 755 ~/.local/bin/hermes-brain-backup
   ```
9. Run a dry run (commits and pushes nothing):
   ```
   ~/.local/bin/hermes-brain-backup --dry-run
   ```
10. Read the file list and add anything unexpected to `.gitignore`.
11. Repeat steps 9 and 10 until the list looks right.
12. Run it once for real and check the commit on GitHub.
13. Test it in a bare environment like cron's:
    ```
    env -i HOME=$HOME PATH=/usr/bin:/bin ~/.local/bin/hermes-brain-backup
    ```
14. Schedule it with `crontab -e` (cron uses the server's time zone):
    ```
    17 3 * * * /home/youruser/.local/bin/hermes-brain-backup
    ```

## If it stops
- `STOP: secret found in: <file>`: the gate works. Add that file to `.gitignore` and dry-run again.
- `STOP: too big for a backup`: a large folder is not ignored yet. The dry run lists files per top-level folder.

## Rules
1. The repository must be private: the backup contains your conversation history and memories.
2. Never hide error output of security steps.
