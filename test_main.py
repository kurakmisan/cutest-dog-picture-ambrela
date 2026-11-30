"""Unit tests for main.py (stdlib only).

Covers: gate accepts the shipped entry, gate rejects oversize /
over-dimension / garbage input, and two runs produce byte-identical
output. Run: python3 -m unittest test_main -v
"""

import hashlib
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

import main

REPO = Path(__file__).resolve().parent


def _make_png(width, height):
    def chunk(kind, payload):
        raw = kind + payload
        return (
            struct.pack(">I", len(payload))
            + raw
            + struct.pack(">I", zlib.crc32(raw) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw_scan = b"\x00" + b"\x00\x00\x00" * width
    idat = zlib.compress(raw_scan * height)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", idat)
        + chunk(b"IEND", b"")
    )


def _make_jpeg(width, height, marker=0xC0):
    # Minimal baseline JPEG: SOI, SOFn, SOS, EOI (no scan data needed for
    # dimension parsing; the gate only reads the SOF header).
    sof = (
        bytes([0xFF, marker])
        + struct.pack(">H", 11)
        + bytes([8])
        + struct.pack(">HH", height, width)
        + bytes([1, 1, 0x11, 0])
    )
    return b"\xff\xd8" + sof + b"\xff\xd9"


class TestGate(unittest.TestCase):
    def test_shipped_entry_passes_gate(self):
        data = (REPO / "entry.png").read_bytes()
        fmt, width, height = main.validate(data)
        self.assertEqual(fmt, "JPEG")
        self.assertEqual((width, height), (1024, 1024))
        self.assertLessEqual(len(data), main.MAX_BYTES)

    def test_oversize_rejected(self):
        with self.assertRaises(SystemExit) as ctx:
            main.validate(b"\xff\xd8\xff" + b"\x00" * main.MAX_BYTES)
        self.assertIn(str(main.MAX_BYTES), str(ctx.exception.code))

    def test_over_dimension_png_rejected(self):
        with self.assertRaises(SystemExit) as ctx:
            main.validate(_make_png(2000, 2000))
        self.assertIn("2000x2000", str(ctx.exception.code))

    def test_over_dimension_jpeg_rejected(self):
        with self.assertRaises(SystemExit) as ctx:
            main.validate(_make_jpeg(2048, 1536))
        self.assertIn("2048x1536", str(ctx.exception.code))

    def test_sof3_lossless_dimensions_parsed(self):
        # SOF3 (lossless JPEG) must be parsed, not silently rejected.
        with self.assertRaises(SystemExit) as ctx:
            main.validate(_make_jpeg(2048, 1536, marker=0xC3))
        self.assertIn("2048x1536", str(ctx.exception.code))

    def test_jpeg_fill_bytes_skipped(self):
        data = b"\xff\xd8" + b"\xff\xff" + _make_jpeg(100, 100)[2:]
        fmt, width, height = main.validate(data)
        self.assertEqual((fmt, width, height), ("JPEG", 100, 100))

    def test_garbage_rejected(self):
        with self.assertRaises(SystemExit):
            main.validate(b"this is not an image at all")

    def test_two_runs_byte_identical(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            for out_dir in (d1, d2):
                env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
                proc = subprocess.run(
                    [sys.executable, str(REPO / "main.py")],
                    env=env,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
            b1 = (Path(d1) / "entry.png").read_bytes()
            b2 = (Path(d2) / "entry.png").read_bytes()
            self.assertEqual(b1, b2)
            self.assertEqual(
                hashlib.sha256(b1).hexdigest(),
                hashlib.sha256((REPO / "entry.png").read_bytes()).hexdigest(),
            )


if __name__ == "__main__":
    unittest.main()
