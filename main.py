#!/usr/bin/env python3
"""Copy the locally rendered newspaper image to the output directory.

Stdlib only: the make.fun grader has no Pillow or Chromium, so the image
is rendered locally and committed as entry.png. This program only
validates the PNG and copies it byte-identically.
"""

import os
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1 * 1024 * 1024


def find_entry():
    candidates = []
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        candidates.append(os.path.join(bot_dir, "entry.png"))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(script_dir, "entry.png"))
    candidates.append(os.path.join(os.getcwd(), "entry.png"))
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("entry.png not found")


def validate(data):
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png is over 1 MiB")
    if data[:8] != PNG_MAGIC:
        raise ValueError("entry.png has bad PNG magic")
    if len(data) < 33:
        raise ValueError("entry.png is too short")
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError("entry.png is not 1024x1024")
    if data[-8:] != b"IEND\xaeB`\x82":
        raise ValueError("entry.png is missing IEND")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    path = find_entry()
    with open(path, "rb") as f:
        data = f.read()
    validate(data)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
