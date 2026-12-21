"""Génère dashboard/favicon.png sans dépendance externe."""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "dashboard" / "favicon.png"
W = H = 64


def pixel(x: int, y: int) -> tuple[int, int, int, int]:
    # rounded square
    rx, ry = min(x, W - 1 - x), min(y, H - 1 - y)
    if rx < 4 and ry < 4 and (4 - rx) ** 2 + (4 - ry) ** 2 > 16:
        return (0, 0, 0, 0)
    # antenna rings
    cx, cy = 32, 28
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    if 16 <= d <= 19 or 9 <= d <= 12:
        return (255, 255, 255, 255)
    if 31 <= x <= 33 and 42 <= y <= 52:
        return (255, 255, 255, 255)
    if 24 <= x <= 40 and 52 <= y <= 56:
        return (255, 255, 255, 255)
    return (0, 163, 161, 255)


def chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        raw.extend(pixel(x, y))

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")
OUT.write_bytes(png)
print(OUT, OUT.stat().st_size)
