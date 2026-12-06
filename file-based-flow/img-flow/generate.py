#!/usr/bin/env python3
"""Make one image with Pollinations and save it.

    python generate.py "prompt text" --width 1200 --height 640 --out jobs/x/attempt-1

Saves <out>.jpg (or .png) and prints the path. Needs a Pollinations key, from the
POLLINATIONS_KEY environment variable or from pollinations.key next to this file
(flow.py setup writes that file). Get a key at https://enter.pollinations.ai

To use another image service, replace this file with one that takes the same
arguments and saves one JPEG, PNG or WEBP at <out>.<extension>.
"""
from __future__ import annotations

import argparse
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

MODEL = "black-forest-labs/flux.2-klein-4b"
ENDPOINT = "https://gen.pollinations.ai/image/"
EXT = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


def key() -> str:
    k = os.environ.get("POLLINATIONS_KEY", "").strip()
    f = Path(__file__).resolve().parent / "pollinations.key"
    if not k and f.exists():
        k = f.read_text(encoding="utf-8").strip()
    if not k:
        sys.exit("no Pollinations key: run 'python flow.py setup' or set POLLINATIONS_KEY")
    return k


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--width", type=int, required=True)
    ap.add_argument("--height", type=int, required=True)
    ap.add_argument("--out", required=True, help="path without extension")
    a = ap.parse_args()

    query = urllib.parse.urlencode({"model": MODEL, "width": a.width, "height": a.height, "seed": -1})
    url = ENDPOINT + urllib.parse.quote(a.prompt, safe="") + "?" + query
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key()}",
                                               "User-Agent": "img-flow/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            ctype = resp.headers.get_content_type()
            data = resp.read()
    except urllib.error.HTTPError as exc:
        sys.exit(f"Pollinations answered {exc.code}: {exc.read()[:300]!r}")
    except urllib.error.URLError as exc:
        sys.exit(f"could not reach Pollinations: {exc.reason}")
    if ctype not in EXT:
        sys.exit(f"Pollinations sent {ctype}, not an image: {data[:200]!r}")
    target = Path(a.out + EXT[ctype])
    target.write_bytes(data)
    print(target)


if __name__ == "__main__":
    main()
