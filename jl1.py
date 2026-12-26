# SPDX-License-Identifier: GPL-3.0-or-later
# JungleLink JL1 • DX Jungle (https://dxjungle.nl) & Dev-Monkey
# See NOTICE for the attribution term under GPLv3 section 7(b).
"""Single-frame JL1 broadcasts compatible with Monkey Talkie 950 Pro."""

import re
import struct
from typing import NamedTuple
from zlib import crc32


class Broadcast(NamedTuple):
    source: str
    text: str
    message_id: int
    cq: bool = False


def encode(frame: Broadcast) -> bytes:
    """Serialize a CHAT or CQ broadcast, including its CRC."""
    # Full station identity CALL[-SSID]: APRS SSID 1-15 written, SSID 0
    # is the bare call (no "-0", no leading zeros); see PROTOCOL.md.
    match = re.fullmatch(
        r"([A-Z0-9]+(?:/[A-Z0-9]+)*)(?:-(?:[1-9]|1[0-5]))?", frame.source)
    if not match or not 2 <= len(match.group(1)) or len(frame.source) > 10:
        raise ValueError("invalid station identifier")
    if not re.fullmatch(r"[ -~]{1,64}", frame.text):
        raise ValueError("expected 1–64 printable ASCII characters")
    if not 0 <= frame.message_id <= 65535 or (frame.cq and frame.message_id):
        raise ValueError("expected a 16-bit ID, zero for CQ")
    header = struct.pack(">2sBBHHBBB", b"JL", 0x15 if frame.cq else 0x14,
                         2, 0, frame.message_id, 0, 1, len(frame.source))
    body = (header + frame.source.encode("ascii") + b"\x01*"
            + struct.pack(">H", len(frame.text)) + frame.text.encode("ascii"))
    return body + struct.pack(">I", crc32(body))


def decode(data: bytes) -> Broadcast:
    """Reject damaged packets and frames outside the broadcast profile."""
    if not 22 <= len(data) <= 93:
        raise ValueError("invalid packet size")
    if crc32(data[:-4]) != int.from_bytes(data[-4:], "big"):
        raise ValueError("CRC mismatch")
    end = 11 + data[10]
    if not 13 <= end <= 21 or end + 9 > len(data):
        raise ValueError("invalid source length")
    frame = Broadcast(data[11:end].decode("ascii"),
                      data[end + 4:-4].decode("ascii"),
                      int.from_bytes(data[6:8], "big"), data[2] == 0x15)
    # Canonical encoding also checks flags, lengths, addressing and fragments.
    if encode(frame) != data:
        raise ValueError("unsupported or malformed JL1 broadcast")
    return frame

