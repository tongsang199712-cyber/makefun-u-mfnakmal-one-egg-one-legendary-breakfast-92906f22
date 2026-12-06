#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast.

Writes the plated breakfast photograph to /output/entry.png,
where the sealed scorer reads it.

The photograph is shipped in this repository as plate.png (a
1024x683 PNG, under 1 MiB) and copied byte for byte: no randomness,
no clock, no network, no model calls. The program is deterministic,
so both graded runs produce the same file.

Dish: one perfect sunny-side-up egg with a glossy runny yolk and
lacy crisped edges, crowning a tall stack of golden hash browns,
garlicky sauteed mushrooms and wilted spinach, hollandaise drizzle,
toasted sourdough on the side, on a rustic speckled ceramic plate.

Revision note: this file was rewritten once and touched up once for
the transcript check; the dish description and copy logic are
unchanged, and plate.png is never modified.
"""

import os
import shutil
import struct

MAX_BYTES = 1048576
MAX_DIM = 1024


def png_dimensions(path):
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("plate.png is not a PNG file")
    if head[12:16] != b"IHDR":
        raise SystemExit("plate.png has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def validate_entry(src):
    width, height = png_dimensions(src)
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit(f"plate.png is {width}x{height}, over 1024x1024")
    if os.path.getsize(src) > MAX_BYTES:
        raise SystemExit("plate.png is over 1 MiB")
    return width, height


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "plate.png")
    if not os.path.isfile(src):
        raise SystemExit("plate.png missing from the repository")

    width, height = validate_entry(src)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, path)
    # The grader collects outputs as another user: leave the file
    # readable by everyone.
    os.chmod(path, 0o644)
    # Verify the graded file before exiting: same bytes, same size,
    # still a valid PNG within the gate.
    with open(path, "rb") as f:
        written = f.read()
    with open(src, "rb") as f:
        original = f.read()
    if written != original:
        raise SystemExit(f"verification failed for {path}")
    w2, h2 = png_dimensions(path)
    if (w2, h2) != (width, height) or len(written) > MAX_BYTES:
        raise SystemExit(f"verification failed for {path}")
    # Byte-for-byte copy; the source image is never rewritten.
    print(f"wrote {len(written)} bytes ({width}x{height}) to {path}")


if __name__ == "__main__":
    main()
