#!/usr/bin/env python3
"""img-flow: one sentence in, one checked image out, you decide at the end.

    python flow.py setup                     # once: generator key + Hermes skill
    python flow.py run "a rocket climbing away from Earth"
    python flow.py yes <job>                 # keep the image -> out/
    python flow.py no  <job> "what is wrong" # try again with your reason
    python flow.py jobs                      # every job and where it stands
    python flow.py status <job>

Every job is a folder under jobs/. Only one step is model work: Hermes writes
prompt.md in a fresh session. This script does the rest and owns state.md.
No packages needed: standard-library Python only.
"""
from __future__ import annotations

import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JOBS = ROOT / "jobs"
GENERATOR = ROOT / "generate.py"          # swap this file to use another image service
HERMES = ["chat", "--oneshot", "-t", "file", "-q"]   # one fresh session, file tools only

DEFAULT_SIZE = "1200x640"
DEFAULT_MUST_NOT = "text, logos, people, hands, watermark"
MAX_ATTEMPTS = 3
MIN_BYTES = 20_000
FIELDS = ("next", "attempts", "gate", "image")


class Stop(Exception):
    """A guard refused the step."""


# ---------- files ----------

def read_kv(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if ":" in line and not line.startswith("#"):
            k, v = line.split(":", 1)
            data[k.strip().lower()] = v.strip()
    return data


def read_state(jdir: Path) -> dict[str, str]:
    state = read_kv(jdir / "state.md")
    for k in FIELDS:
        state.setdefault(k, "-")
    return state


def write_state(jdir: Path, state: dict[str, str]) -> None:
    (jdir / "state.md").write_text(
        "".join(f"{k}: {state.get(k, '-')}\n" for k in FIELDS), encoding="utf-8")


def log(jdir: Path, line: str) -> None:
    with (jdir / "log.md").open("a", encoding="utf-8") as fh:
        fh.write(f"- {line}\n")


def size_of(jdir: Path) -> tuple[int, int]:
    raw = read_kv(jdir / "brief.md").get("size", "")
    m = re.fullmatch(r"(\d+)\s*x\s*(\d+)", raw.lower())
    if not m:
        raise Stop(f"brief.md needs a line like 'size: 1200x640' (found {raw!r})")
    return int(m.group(1)), int(m.group(2))


def job_dir(job: str) -> Path:
    jdir = JOBS / job
    if not (jdir / "state.md").exists():
        raise Stop(f"no job called {job!r}; see: python flow.py jobs")
    return jdir


# ---------- image facts without extra packages ----------

def image_info(path: Path) -> tuple[str, int, int]:
    """Return (format, width, height) for JPEG, PNG or WEBP; raise ValueError otherwise."""
    b = path.read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", b[16:24])
        return "PNG", w, h
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        kind = b[12:16]
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", b[26:30])
            return "WEBP", w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            v = int.from_bytes(b[21:25], "little")
            return "WEBP", (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
        if kind == b"VP8X":
            return "WEBP", int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            marker = b[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = struct.unpack(">H", b[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return "JPEG", w, h
            i += 2 + seg
    raise ValueError("not a JPEG, PNG or WEBP file")


# ---------- the steps ----------

def slug_for(text: str) -> str:
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in {"a", "an", "the", "of", "from", "with", "and", "in", "on", "at", "to"}]
    base = "-".join(words[:4]) or "image"
    base = base[:30].strip("-")
    n = 1
    while (JOBS / f"{base}-{n:02d}").exists():
        n += 1
    return f"{base}-{n:02d}"


def new_job(description: str, size: str) -> Path:
    if len(description.strip()) < 5:
        raise Stop("describe the image in a few words")
    if not re.fullmatch(r"\d+x\d+", size):
        raise Stop(f"size must look like 1200x640, not {size!r}")
    slug = slug_for(description)
    jdir = JOBS / slug
    (jdir / "out").mkdir(parents=True)
    (jdir / "brief.md").write_text(
        f"# Brief: {slug}\n"
        f"must: {description.strip()}\n"
        f"must not: {DEFAULT_MUST_NOT}\n"
        f"size: {size}\n", encoding="utf-8")
    write_state(jdir, {"next": "prompt", "attempts": "0", "gate": "none", "image": "-"})
    log(jdir, f"job created from: {description.strip()}")
    return jdir


def step_prompt(jdir: Path) -> None:
    """The only model step: Hermes writes prompt.md in a fresh session."""
    exe = shutil.which("hermes")
    if not exe:
        raise Stop("the 'hermes' command was not found; is Hermes installed and on PATH?")
    prompt_f = jdir / "prompt.md"
    prompt_f.unlink(missing_ok=True)
    feedback = jdir / "feedback.md"
    ask = (f"Write the image prompt for job {jdir.name}. Read {jdir / 'brief.md'}"
           + (f" and {feedback}" if feedback.exists() else "")
           + f", then write the prompt to {prompt_f}. Use these exact paths; do not search.")
    proc = subprocess.run([exe, *HERMES, ask], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=600)
    text = prompt_f.read_text(encoding="utf-8").strip() if prompt_f.exists() else ""
    if len(text) < 40:
        tail = ((proc.stdout or "") + (proc.stderr or ""))[-400:]
        raise Stop(f"Hermes did not write a usable prompt.md (exit {proc.returncode}):\n{tail}")
    log(jdir, f"prompt written by Hermes ({len(text)} characters)")


def step_generate(jdir: Path, state: dict[str, str]) -> None:
    attempts = int(state["attempts"])
    if attempts >= MAX_ATTEMPTS:
        raise Stop(f"{MAX_ATTEMPTS} attempts used")
    w, h = size_of(jdir)
    base = jdir / f"attempt-{attempts + 1}"
    proc = subprocess.run([sys.executable, str(GENERATOR), (jdir / "prompt.md").read_text(encoding="utf-8").strip(),
                           "--width", str(w), "--height", str(h), "--out", str(base)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    made = sorted(jdir.glob(base.name + ".*"))
    if proc.returncode != 0 or not made:
        tail = ((proc.stdout or "") + (proc.stderr or ""))[-400:]
        raise Stop(f"the generator failed (exit {proc.returncode}):\n{tail}")
    state["attempts"] = str(attempts + 1)
    state["image"] = made[0].name
    log(jdir, f"attempt {attempts + 1}: {made[0].name} ({made[0].stat().st_size:,} bytes)")


def step_check(jdir: Path, state: dict[str, str]) -> list[str]:
    """Mechanical only: the file, not the picture. The picture is your call."""
    img = jdir / state["image"]
    want = size_of(jdir)
    problems: list[str] = []
    if not img.exists():
        return [f"image missing: {img.name}"]
    if img.stat().st_size < MIN_BYTES:
        problems.append(f"file too small: {img.stat().st_size:,} bytes")
    try:
        fmt, w, h = image_info(img)
        if (w, h) != want:
            problems.append(f"size {w}x{h}, brief asks {want[0]}x{want[1]}")
    except ValueError as exc:
        problems.append(str(exc))
    log(jdir, f"check of {img.name}: " + ("PASS" if not problems else "FAIL: " + "; ".join(problems)))
    return problems


def advance(jdir: Path) -> str:
    """Run every step that needs no human until the gate or a stop."""
    state = read_state(jdir)
    while True:
        try:
            if state["next"] == "prompt":
                step_prompt(jdir)
                state["next"] = "generate"
            elif state["next"] == "generate":
                step_generate(jdir, state)
                state["next"] = "check"
            elif state["next"] == "check":
                problems = step_check(jdir, state)
                if problems:
                    with (jdir / "feedback.md").open("a", encoding="utf-8") as fh:
                        fh.write(f"## Attempt {state['attempts']} failed the file check\n"
                                 + "".join(f"- {p}\n" for p in problems))
                    if int(state["attempts"]) >= MAX_ATTEMPTS:
                        raise Stop(f"{MAX_ATTEMPTS} attempts used; the last one failed the file check")
                    state["next"] = "prompt"
                else:
                    state["next"], state["gate"] = "gate", "waiting"
                    write_state(jdir, state)
                    return "waiting"
            else:
                return state["next"]
        except Stop as exc:
            state["next"] = "stop"
            write_state(jdir, state)
            log(jdir, f"STOP: {exc}")
            print(f"STOP {jdir.name}: {exc}")
            return "stop"
        write_state(jdir, state)


def report(jdir: Path, outcome: str, ask: bool) -> int:
    if outcome != "waiting":
        return 1 if outcome == "stop" else 0
    img = jdir / read_state(jdir)["image"]
    print(f"Image ready: {img}")
    if not ask:
        print(f"WAITING {jdir.name} {img}")
        return 0
    answer = input("Keep it? Type y, or what is wrong: ").strip()
    if answer.lower() in {"y", "yes"}:
        return cmd_yes(jdir.name)
    return cmd_no(jdir.name, answer or "not good enough", ask=True)


# ---------- commands ----------

def cmd_run(description: str, size: str, ask: bool) -> int:
    jdir = new_job(description, size)
    print(f"job: {jdir.name}")
    return report(jdir, advance(jdir), ask)


def cmd_yes(job: str) -> int:
    jdir = job_dir(job)
    state = read_state(jdir)
    if state["gate"] != "waiting":
        raise Stop(f"{job} is not waiting for you (next: {state['next']})")
    img = jdir / state["image"]
    target = jdir / "out" / f"{job}{img.suffix.lower()}"
    shutil.copy2(img, target)
    state["gate"], state["next"] = "approved", "done"
    write_state(jdir, state)
    log(jdir, f"approved by you, delivered to out/{target.name}")
    print(f"DONE {job} {target}")
    return 0


def cmd_no(job: str, reason: str, ask: bool = False) -> int:
    jdir = job_dir(job)
    state = read_state(jdir)
    if state["gate"] != "waiting":
        raise Stop(f"{job} is not waiting for you (next: {state['next']})")
    with (jdir / "feedback.md").open("a", encoding="utf-8") as fh:
        fh.write(f"## You rejected attempt {state['attempts']}\n- {reason}\n")
    log(jdir, f"rejected by you: {reason}")
    if int(state["attempts"]) >= MAX_ATTEMPTS:
        state["gate"], state["next"] = "none", "stop"
        write_state(jdir, state)
        print(f"STOP {job}: {MAX_ATTEMPTS} attempts used; start a new job with a clearer description")
        return 1
    state["gate"], state["next"] = "none", "prompt"
    write_state(jdir, state)
    return report(jdir, advance(jdir), ask)


def cmd_jobs() -> int:
    JOBS.mkdir(exist_ok=True)
    for d in sorted(p for p in JOBS.iterdir() if (p / "state.md").exists()):
        s = read_state(d)
        print(f"{d.name:34} next={s['next']:9} attempts={s['attempts']} gate={s['gate']}")
    return 0


def cmd_status(job: str) -> int:
    jdir = job_dir(job)
    print((jdir / "state.md").read_text(encoding="utf-8"), end="")
    print((jdir / "log.md").read_text(encoding="utf-8"), end="")
    return 0


def hermes_skills_dir() -> Path:
    if os.environ.get("HERMES_HOME"):
        return Path(os.environ["HERMES_HOME"]) / "skills"
    local = os.environ.get("LOCALAPPDATA")
    if local and (Path(local) / "hermes").exists():
        return Path(local) / "hermes" / "skills"
    return Path.home() / ".hermes" / "skills"


def cmd_setup(skills_dir: str | None) -> int:
    key_file = ROOT / "pollinations.key"
    if not key_file.exists() and not os.environ.get("POLLINATIONS_KEY"):
        import getpass
        key = getpass.getpass("Paste your Pollinations key (input stays hidden), then Enter: ").strip()
        if not key:
            raise Stop("no key given; get one at https://enter.pollinations.ai and run setup again")
        key_file.write_text(key + "\n", encoding="utf-8")
        print(f"key saved in {key_file.name} (keep this file to yourself)")
    target = Path(skills_dir) if skills_dir else hermes_skills_dir()
    skill = (ROOT / "skill" / "SKILL.md").read_text(encoding="utf-8")
    skill = skill.replace("{PYTHON}", sys.executable).replace("{FLOW}", str(ROOT / "flow.py"))
    (target / "img-flow").mkdir(parents=True, exist_ok=True)
    (target / "img-flow" / "SKILL.md").write_text(skill, encoding="utf-8")
    JOBS.mkdir(exist_ok=True)
    print(f"Hermes skill installed: {target / 'img-flow' / 'SKILL.md'}")
    print('Ready. In Hermes, type: /img-flow a rocket climbing away from Earth')
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help", "help"}:
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    ask = "--no-ask" not in args and sys.stdin.isatty()
    args = [a for a in args if a != "--no-ask"]
    size = DEFAULT_SIZE
    if "--size" in args:
        i = args.index("--size")
        size, args = args[i + 1], args[:i] + args[i + 2:]
    try:
        if cmd == "setup":
            return cmd_setup(args[1] if args[:1] == ["--skills-dir"] and len(args) > 1 else None)
        if cmd == "jobs":
            return cmd_jobs()
        if cmd == "run" and args:
            return cmd_run(" ".join(args), size, ask)
        if cmd == "yes" and args:
            return cmd_yes(args[0])
        if cmd == "no" and args:
            return cmd_no(args[0], " ".join(args[1:]) or "not good enough", ask)
        if cmd == "status" and args:
            return cmd_status(args[0])
        print(__doc__)
        return 2
    except Stop as exc:
        print(f"REFUSED: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
