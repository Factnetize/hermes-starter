# img-flow

One sentence in, one checked image out. You only decide at the end: keep it or say what is wrong.

## Set it up once

1. Unzip this folder somewhere it can stay, for example your Documents folder.
2. Get a Pollinations key at https://enter.pollinations.ai
3. Double-click `setup.cmd` (Windows), or run `python flow.py setup`, and paste the key.
   Setup saves the key in `pollinations.key` and installs the Hermes skill `img-flow`.

## Make an image

In Hermes (Desktop or a chat app), type:

```
/img-flow a rocket climbing away from a small Earth, big bright flame
```

Hermes tells you where the image is and asks whether to keep it. Answer `yes`, or say what is wrong,
for example `the flame is cut off`. The kept image lands in `jobs/<job>/out/`.

Without Hermes chat, in a terminal in this folder:

```
python flow.py run "a rocket climbing away from a small Earth, big bright flame"
```

The script asks the same question in the terminal.

## What is in here

```
flow.py        the flow: every step, the check, the limit, the state
generate.py    makes one image with Pollinations (swap it for another service)
AGENTS.md      the rules Hermes gets when it writes the prompt
skill/         the Hermes skill that setup installs
setup.cmd      double-click setup for Windows
jobs/          one folder per image, made on the first run
```

A job folder holds `brief.md` (your sentence), `prompt.md` (written by Hermes), `attempt-N.jpg`,
`feedback.md` (what failed or what you rejected), `log.md` (every step), `state.md` (owned by
`flow.py`) and `out/`.

## Rules the flow keeps

- Hermes writes only `prompt.md`, in a fresh session started with the file toolset (`-t file`). `flow.py` does the rest.
- The check is mechanical: the file exists, is at least 20,000 bytes, is a JPEG, PNG or WEBP, and has
  the exact size from the brief (1200x640 unless you add `--size 1024x1024`). It cannot judge the
  picture; that is your yes or no.
- At most 3 attempts per job, then it stops and says why.

Other commands: `python flow.py jobs` (every job and where it stands), `python flow.py status <job>`.
Standard-library Python only; no packages to install.
