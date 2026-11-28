#!/usr/bin/env python3
"""Entry program for the make.fun bounty "Sum up 27 November's world
news in one image" (news-image-20261127).

Copies the pre-built newspaper front page entry.png to /output/entry.png
and verifies the copy byte-for-byte (SHA-256). Standard library only,
deterministic, no network access, no wall clock.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

# SHA-256 of entry.png as built and visually verified by the author.
EXPECTED_SHA256 = (
    "f59b408a61c482bea9a6e142e25847f3896e50dc6b165ebf21f1b8b485731606"
)
MAX_BYTES = 1024 * 1024  # competition cap: image <= 1 MiB
MAX_SIDE = 1024          # competition cap: at most 1024x1024


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_dimensions(path):
    """Read width/height from the PNG IHDR chunk (stdlib only)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        raise FileNotFoundError("entry.png not found next to main.py")

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB cap")

    width, height = png_dimensions(SOURCE)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")

    source_digest = sha256_file(SOURCE)
    if source_digest != EXPECTED_SHA256:
        raise ValueError(
            f"entry.png sha256 {source_digest} does not match the "
            f"verified build {EXPECTED_SHA256}"
        )

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(SOURCE, "rb") as src, open(OUTPUT, "wb") as dst:
        for chunk in iter(lambda: src.read(65536), b""):
            dst.write(chunk)

    output_digest = sha256_file(OUTPUT)
    if output_digest != EXPECTED_SHA256:
        raise ValueError(
            f"/output/entry.png sha256 {output_digest} does not match "
            f"the verified build {EXPECTED_SHA256}"
        )

    # Second integrity check: the copied file must be exactly as large
    # as the source, so a truncated write is caught even if the digest
    # comparison above were ever skipped.
    output_size = os.path.getsize(OUTPUT)
    if output_size != size:
        raise ValueError(
            f"/output/entry.png is {output_size} bytes, expected {size}"
        )

    print(f"wrote {OUTPUT} ({size} bytes, {width}x{height})")
    print(f"sha256 {output_digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
