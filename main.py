"""Cutest Dog Picture Showdown — entry program.

Copies the entry image (entry.png, shipped in this repository) to
``$MAKEFUN_OUTPUT_DIR/entry.png`` (default ``/output``), after a gate
self-check that mirrors the competition gate: the file must be a whole
PNG or JPEG, at most 1 MiB (1,048,576 bytes) and at most 1024x1024 pixels.
Dimensions are parsed from the image header itself (PNG IHDR chunk,
or JPEG SOF marker) — never trusted from the filename.

Stdlib only. Deterministic: no network, no randomness, no clock, no
environment input besides MAKEFUN_OUTPUT_DIR. After writing, the output
is read back and verified byte-identical to the source.
"""

import hashlib
import os
import struct
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024

SOURCE = Path(__file__).resolve().parent / "entry.png"

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def _png_dimensions(data):
    """Return (width, height) from a PNG IHDR chunk, or None."""
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def _jpeg_dimensions(data):
    """Return (width, height) from a JPEG SOF marker, or None.

    Accepts every SOF marker (SOF0-SOF3, SOF5-SOF7, SOF9-SOF11,
    SOF13-SOF15), skips 0xFF fill bytes, and stops at SOS (0xDA) since
    scan data after it is not a header.
    """
    if len(data) < 4 or data[:3] != JPEG_MAGIC:
        return None
    sof_markers = {
        0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
        0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
    }
    pos = 2
    while pos + 9 <= len(data):
        if data[pos] != 0xFF:
            return None
        # Skip 0xFF fill bytes; the next non-0xFF byte is the marker.
        pos += 1
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            return None
        marker = data[pos]
        pos += 1
        if marker == 0x00:  # stuffed byte, not a marker; keep scanning
            continue
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            continue
        if marker == 0xDA:  # SOS: scan data follows, no more headers
            return None
        if pos + 2 > len(data):
            return None
        length = struct.unpack(">H", data[pos:pos + 2])[0]
        if length < 2 or pos + length > len(data):
            return None
        if marker in sof_markers:
            height, width = struct.unpack(">HH", data[pos + 3:pos + 7])
            return width, height
        pos += length
    return None


def image_dimensions(data):
    """Return (width, height, format) or raise SystemExit with the facts."""
    dims = _png_dimensions(data)
    if dims is not None:
        return dims[0], dims[1], "PNG"
    dims = _jpeg_dimensions(data)
    if dims is not None:
        return dims[0], dims[1], "JPEG"
    raise SystemExit(
        "entry image is not a whole PNG or JPEG "
        "(first bytes: %s)" % data[:8].hex()
    )


def validate(data):
    """Gate-check the image bytes; raise SystemExit quoting real values."""
    size = len(data)
    if size > MAX_BYTES:
        raise SystemExit(
            "entry image is %d bytes, over the 1 MiB limit (%d bytes)"
            % (size, MAX_BYTES)
        )
    width, height, fmt = image_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise SystemExit(
            "entry image is %dx%d pixels, over the 1024x1024 limit"
            % (width, height)
        )
    return fmt, width, height


def write_entry():
    """Copy entry.png to the output directory with read-back verification."""
    data = SOURCE.read_bytes()
    fmt, width, height = validate(data)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    with open(out_path, "wb") as fh:
        fh.write(data)
    written = out_path.read_bytes()
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        raise SystemExit("read-back verification failed: output differs from entry.png")
    print(
        "wrote %s (%s, %dx%d, %d bytes, sha256 %s)"
        % (
            out_path,
            fmt,
            width,
            height,
            len(data),
            hashlib.sha256(data).hexdigest(),
        )
    )
    return out_path


if __name__ == "__main__":
    # SystemExit raised by validate()/write_entry() prints its message
    # to stderr exactly once and exits non-zero; no extra handling.
    write_entry()
