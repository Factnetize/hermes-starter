#!/usr/bin/env python3
"""Daily self-test for a Hermes Agent setup (no AI, no tokens used).

Silent when everything works. Prints one short report when a check fails, so a
cron job with --deliver can send it to Telegram.

Runs at most once per calendar day and only when the computer has been on for a
few minutes, so a fresh boot does not raise a false alarm.

Usage:
  python selftest.py                    # as the cron job: gates on, silent on green
  python selftest.py --force            # ignore the gates, do not update state
  python selftest.py --verbose          # also show passing checks (implies --force)
  python selftest.py --config my.yaml   # use another config file

Works without any setup: built-in checks cover the Hermes folder, config.yaml,
the gateway, internet access and failed cron jobs. On the first run it copies
selftest.config.example.yaml to selftest.config.yaml; edit that only to add
your own URLs, ports, commands or config values.
Needs Python 3.9+ and PyYAML (uv run --with pyyaml selftest.py). Reads no secrets.
"""
import argparse, datetime as dt, json, os, socket, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--force", action="store_true")
ap.add_argument("--verbose", action="store_true")
ap.add_argument("--config", default=str(Path(__file__).with_name("selftest.config.yaml")))
args = ap.parse_args()
FORCE = args.force or args.verbose

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is missing: pip install pyyaml")
cfg_path = Path(args.config)
example = Path(__file__).with_name("selftest.config.example.yaml")
if not cfg_path.exists() and example.exists():
    try:  # first run: create the editable config from the example
        cfg_path.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"Created {cfg_path.name}; edit it to add your own checks.", file=sys.stderr)
    except OSError:
        pass
CFG = (yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}) if cfg_path.exists() else {}

HERMES = Path(os.environ.get("HERMES_HOME") or CFG.get("hermes_home") or Path.home() / ".hermes").expanduser()
STATE = HERMES / "cron" / "selftest_state.json"
SELF_NAME = CFG.get("self_job_name", "Selftest")
MIN_UPTIME_MIN = int(CFG.get("min_uptime_minutes", 15))
results = []  # (ok, name, detail)


def mask(text):
    """Hide the home folder and user name so screenshots and messages stay private."""
    text = str(text)
    home = str(Path.home())
    for h in {home, home.replace("\\", "/")}:
        text = text.replace(h, "~")
    user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
    if len(user) > 2:
        text = text.replace(user, "<you>")
    return text


def check(name):
    """Run the decorated function now; a crashing check becomes a failed check."""
    def wrap(fn):
        try:
            ok, detail = fn()
        except Exception as e:
            ok, detail = False, f"check crashed: {type(e).__name__}: {str(e)[:150]}"
        results.append((ok, name, mask(detail)))
        return fn
    return wrap


def uptime_minutes():
    """Minutes since boot, or None when this platform cannot tell."""
    if sys.platform == "win32":
        import ctypes
        return ctypes.windll.kernel32.GetTickCount64() / 60000
    try:
        return float(Path("/proc/uptime").read_text().split()[0]) / 60
    except Exception:
        pass
    try:  # macOS
        out = subprocess.run(["sysctl", "-n", "kern.boottime"], capture_output=True, text=True).stdout
        boot = int(out.split("sec =")[1].split(",")[0])
        return (dt.datetime.now().timestamp() - boot) / 60
    except Exception:
        return None


# ---------- gates ----------
if not FORCE:
    up = uptime_minutes()
    if up is not None and up < MIN_UPTIME_MIN:
        sys.exit(0)
    try:
        if json.loads(STATE.read_text(encoding="utf-8")).get("last_date") == dt.date.today().isoformat():
            sys.exit(0)
    except Exception:
        pass

# Window for the cron check: since the last run, else the last 24 hours.
SINCE = dt.datetime.now().astimezone() - dt.timedelta(hours=24)
try:
    SINCE = dt.datetime.fromisoformat(json.loads(STATE.read_text(encoding="utf-8"))["last_run"]).astimezone()
except Exception:
    pass

# ---------- checks ----------
@check("Hermes folder")
def _():
    return HERMES.is_dir(), str(HERMES) if HERMES.is_dir() else f"{HERMES} not found (set hermes_home or HERMES_HOME)"


@check("Hermes config.yaml readable")
def _():
    data = yaml.safe_load((HERMES / "config.yaml").read_text(encoding="utf-8"))
    return isinstance(data, dict), "ok" if isinstance(data, dict) else "empty or not a mapping"


@check("Internet access")
def _():
    try:
        with urllib.request.urlopen("https://github.com", timeout=15) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code  # any HTTP answer proves the connection works
    return code < 500, f"HTTP {code}"


@check("Gateway process")
def _():
    pidfile = HERMES / "gateway.pid"
    if not pidfile.exists():
        return True, "no gateway.pid (gateway not used or stopped cleanly)"
    raw = pidfile.read_text(encoding="utf-8").strip()
    try:
        pid = int(json.loads(raw)["pid"] if raw.startswith("{") else raw)
    except Exception:
        return True, "gateway.pid has an unknown format, skipped"
    if sys.platform == "win32":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
        alive = str(pid) in out
    else:
        try:
            os.kill(pid, 0); alive = True
        except OSError:
            alive = False
    return alive, f"pid {pid} running" if alive else f"pid {pid} is gone: gateway not running (hermes gateway start)"


for key, want in (CFG.get("config_values") or {}).items():
    @check(f"Hermes setting {key}")
    def _(key=key, want=want):
        data = yaml.safe_load((HERMES / "config.yaml").read_text(encoding="utf-8")) or {}
        val = data
        for part in key.split("."):
            val = val.get(part) if isinstance(val, dict) else None
        return val == want, f"{key} = {val!r} (expected {want!r})"

for url in CFG.get("urls") or []:
    @check(f"URL {url}")
    def _(url=url):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=20) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code  # 401/405 means the server is alive but wants auth or POST
        return code < 500, f"HTTP {code}"

for port, label in (CFG.get("ports") or {}).items():
    @check(f"Port {port}: {label}")
    def _(port=int(port)):
        with socket.socket() as s:
            s.settimeout(3)
            ok = s.connect_ex(("127.0.0.1", port)) == 0
        return ok, "listening" if ok else "closed (service not started?)"

for name, cmd in (CFG.get("commands") or {}).items():
    @check(f"Command {name}")
    def _(cmd=cmd):
        r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=60)
        return r.returncode == 0, "ok" if r.returncode == 0 else f"exit {r.returncode}: {r.stderr.strip()[:100]}"


@check("Cron jobs since last run")
def _():
    if not (HERMES / "cron" / "jobs.json").exists():
        return True, "no cron jobs yet"
    d = json.loads((HERMES / "cron" / "jobs.json").read_text(encoding="utf-8"))
    jobs = d["jobs"] if isinstance(d, dict) else d
    bad = []
    for j in jobs:
        if j.get("name") == SELF_NAME or not j.get("last_run_at"):
            continue
        try:
            when = dt.datetime.fromisoformat(j["last_run_at"])
            if when.tzinfo is None:
                when = when.astimezone()
        except ValueError:
            continue
        if when < SINCE:
            continue
        if j.get("last_status") not in (None, "ok", "silent") or j.get("last_delivery_error"):
            why = j.get("last_error") or j.get("last_delivery_error") or j.get("last_status") or ""
            bad.append(f"{j.get('name')}: {str(why)[:80]}")
    return not bad, "no failures" if not bad else "; ".join(bad)


# ---------- output ----------
if not FORCE:
    STATE.write_text(json.dumps({"last_date": dt.date.today().isoformat(),
                                 "last_run": dt.datetime.now().isoformat(timespec="seconds"),
                                 "failed": [n for ok, n, _ in results if not ok]}), encoding="utf-8")

failed = [(n, d) for ok, n, d in results if not ok]
if args.verbose:
    for ok, n, d in results:
        print(f"{'OK  ' if ok else 'FAIL'} {n}: {d}")
elif failed:
    print(f"Hermes selftest: {len(failed)} of {len(results)} checks failed")
    for n, d in failed:
        print(f"- {n}: {d}")
