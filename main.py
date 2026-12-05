"""Copy the pre-rendered front page to the output directory.

THE WORLD — Saturday 5 December 2026 (news-image-20261205).
The image was rendered locally by the builder and is shipped in this
repository as entry.png; this program only validates it and copies it
to $MAKEFUN_OUTPUT_DIR (default /output) as entry.png.

Standard library only: hashlib, os, shutil, struct, sys.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE = "entry.png"
MAX_BYTES = 1048576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def read_png_chunks(data):
    """Yield (type, payload) for each chunk of a PNG byte string."""
    pos = len(PNG_MAGIC)
    while pos < len(data):
        if pos + 8 > len(data):
            fail("truncated PNG chunk header")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            fail("truncated PNG chunk: " + ctype.decode("latin-1"))
        yield ctype, data[pos + 8:pos + 8 + length]
        pos = end


def validate_png(data):
    """Check the bytes are a whole 1024x1024 PNG of at most 1 MiB."""
    if len(data) > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    if len(data) < len(PNG_MAGIC) + 8 or data[:8] != PNG_MAGIC:
        fail("entry.png does not start with the PNG magic bytes")
    chunks = list(read_png_chunks(data))
    if not chunks or chunks[0][0] != b"IHDR":
        fail("first PNG chunk is not IHDR")
    if chunks[-1][0] != b"IEND":
        fail("last PNG chunk is not IEND")
    # The file must end exactly at IEND: no trailing bytes allowed.
    pos = len(PNG_MAGIC)
    for ctype, payload in chunks:
        pos += 8 + len(payload) + 4
    if pos != len(data):
        fail("trailing bytes after the IEND chunk")
    ihdr = chunks[0][1]
    if len(ihdr) < 13:
        fail("IHDR chunk is too short")
    width, height = struct.unpack(">II", ihdr[:8])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("image is %dx%d, expected 1024x1024" % (width, height))
    if not any(ctype == b"IDAT" for ctype, _ in chunks):
        fail("PNG holds no IDAT chunk")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        with open(source_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read entry.png: " + str(exc))
    validate_png(data)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        shutil.copyfile(source_path, out_path)
    except OSError as exc:
        fail("cannot write output: " + str(exc))
    with open(out_path, "rb") as handle:
        copied = handle.read()
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(data).hexdigest():
        fail("copied file differs from entry.png")
    print("wrote %s (%d bytes, sha256 %s)"
          % (out_path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
