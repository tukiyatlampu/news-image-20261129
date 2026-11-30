#!/usr/bin/env python3
"""news-image-20261129: grader entrypoint — ship the committed poster.

The poster itself is drawn at build time by draw.py (stdlib + Pillow) and
committed to this repository as entry.png, sitting beside this file. The
server grader runs this entrypoint in the pinned official python image,
which ships no third-party packages at all — no Pillow — so the graded
path must be standard library only. The competition rules bless exactly
this shape: "the simplest entry is a repository holding the image and a
one-line program that copies it there; a program may also draw it."

Behaviour: copy the committed entry.png to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png), atomically (temp file in the same directory,
then os.replace), after checking the source exists and really is a PNG.
Fully deterministic: the output bytes are the committed bytes, so the
grader's two runs write identical output.
"""

import os
import shutil
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576  # the competition caps the image at 1 MiB


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(src):
        return fail(f"committed poster not found: {src}")
    if os.path.exists(out_dir) and not os.path.isdir(out_dir):
        return fail(f"output path is not a directory: {out_dir}")
    with open(src, "rb") as fh:
        head = fh.read(len(PNG_SIGNATURE))
    if head != PNG_SIGNATURE:
        return fail(f"source is not a PNG (bad signature): {src}")
    src_size = os.path.getsize(src)
    if src_size > MAX_BYTES:
        return fail(
            f"source exceeds the 1 MiB competition cap: {src_size} bytes"
        )

    os.makedirs(out_dir, exist_ok=True)
    tmp = os.path.join(out_dir, ".entry.png.tmp")
    shutil.copyfile(src, tmp)
    if os.path.getsize(tmp) != src_size:
        os.unlink(tmp)
        return fail(f"copy size mismatch: {tmp} != {src_size} bytes")
    with open(tmp, "rb") as fh:
        copied_head = fh.read(len(PNG_SIGNATURE))
    if copied_head != PNG_SIGNATURE:
        os.unlink(tmp)
        return fail(f"copied file lost its PNG signature: {tmp}")
    os.replace(tmp, dst)

    print(f"wrote {dst} {src_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
