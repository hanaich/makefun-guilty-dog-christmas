#!/usr/bin/env python3
"""Write the entry image for the make.fun bounty
"Caught Red-Pawed: The Guilty Dog Christmas Picture Contest".

The picture: a chubby golden retriever sits bolt upright beside a
ruined Christmas dinner, wearing a Santa hat tangled in Christmas
lights and its most convincing innocent face -- huge sideways
eyes, raised brows, tight guilty smile. The evidence says
otherwise: a turkey drumstick bone sticks out of the corner of
its mouth, gravy drips down its muzzle and chest, one front leg
is stained bright cranberry-red, and a trail of red cranberry
paw prints leads across the tablecloth and rug from the
half-eaten turkey straight to the dog. Clearly, it was just
sitting there the whole time.

Gate notes: the artwork ships beside this script as ``entry.png``
(1024x1024 PNG, 676,187 bytes, under the 1 MiB limit; quantized
to 256 colours so the file stays lean for the smaller-file
tie-break without hurting the picture). This program copies that
file byte-for-byte to ``$MAKEFUN_OUTPUT_DIR/entry.png`` (default
``/output/entry.png``), so the output is deterministic and
byte-identical on every run. Only the Python standard library
is used.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB gate limit
# sha256 of the artwork shipped as entry.png (676,187 bytes).
EXPECTED_SHA256 = (
    "008ffdad788d58971a3e460312267728e290e05e0699eb1ece257169436cf62e"
)


def validate_png(path: Path) -> None:
    """Check the source artwork before copying it.

    Verifies the PNG signature, the 1024x1024 dimensions from the
    IHDR chunk, the 1 MiB size limit and the expected sha256.
    Raises SystemExit with a clear message if anything is off, so
    a broken or swapped asset fails loudly instead of producing
    a bad entry.
    """
    if not path.is_file():
        raise SystemExit(f"error: entry image not found: {path}")
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise SystemExit(
            f"error: entry.png is {size} bytes, over the 1 MiB limit"
        )
    data = path.read_bytes()
    if data[:8] != PNG_SIGNATURE:
        raise SystemExit("error: entry.png is not a PNG file")
    # IHDR is the first chunk: 8-byte signature, 4-byte length,
    # 4-byte type, then width and height as big-endian uint32.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            f"error: entry.png is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(
            f"error: entry.png sha256 {digest} does not match "
            f"the expected artwork {EXPECTED_SHA256}"
        )


def main() -> int:
    # The artwork lives beside this script in the repository, so
    # resolve it relative to __file__ rather than the caller's
    # working directory -- the harness may run us from anywhere.
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    validate_png(source)
    output_dir = Path(
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("OUTPUT_DIR")
        or "/output"
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    shutil.copyfile(source, destination)
    print(f"wrote {destination} ({destination.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
