#!/usr/bin/env python3
"""One Image: A Cat Working the Night Shift at a Convenience Store.

Writes the entry picture to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png when that is set). The picture: a small
tabby in a teal staff vest with a blank name tag, standing on stacked
crates behind the checkout counter so it can reach the till, one paw
flat on the barcode scanner over a single cup of instant noodles,
staring at the viewer with half-lidded deadpan eyes. Snack shelves
and a drink fridge glow behind it; the wall clock reads 3 a.m.

Eight candidate scenes were drafted in CANDIDATES.md and three were
generated; this one won because every judged element — cat, till and
scanner, counter, store setting, the 3 a.m. clock — reads in a single
glance, and the eye contact carries the tired-professional joke. The
generated picture was converted to a 1024x1024 PNG and quantized to
256 colours so it stays well under the gate's 1 MiB cap.
"""

import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
MAX_BYTES = 1_048_576


def png_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a PNG IHDR chunk."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> None:
    data = SOURCE.read_bytes()
    assert len(data) <= MAX_BYTES, len(data)
    assert png_size(data) == (1024, 1024), png_size(data)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(SOURCE, target)

    # The grader reads /output as another user: leave the picture
    # readable by everyone, whatever the umask was. The output folder
    # itself is the grader's mount point, owned by root, so chmod on
    # it fails with EPERM for the program's user; only chmod a folder
    # this program owns (a local test directory, say).
    target.chmod(0o644)
    try:
        out_dir.chmod(0o755)
    except PermissionError:
        pass

    written = target.read_bytes()
    assert written == data
    assert png_size(written) == (1024, 1024)
    print(f"wrote {target}: {len(written)} bytes, 1024x1024 PNG")


if __name__ == "__main__":
    main()
