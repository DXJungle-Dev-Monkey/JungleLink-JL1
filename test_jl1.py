# SPDX-License-Identifier: GPL-3.0-or-later
# DX Jungle (https://dxjungle.nl) & Dev-Monkey • see NOTICE
import unittest
from zlib import crc32

from jl1 import Broadcast, decode, encode

VECTOR = bytes.fromhex(
    "4a4c140200001234000106 50443158595a 012a 000d "
    "48616c6c6f204a756e676c6521 25d20172"
)
CHAT = Broadcast("PD1XYZ", "Hallo Jungle!", 0x1234)


class TestBroadcast(unittest.TestCase):
    def test_radio_vector(self):
        self.assertEqual(encode(CHAT), VECTOR)
        self.assertEqual(decode(VECTOR), CHAT)

    def test_boundaries(self):
        for frame in (Broadcast("AB", "!", 0, True),
                      Broadcast("PD1XYZ-7", "Hallo Jungle!", 0x1234),
                      Broadcast("PD1XYZ-15", "!", 1),
                      Broadcast("PD1XYZ/123", "~" * 64, 65535)):
            self.assertEqual(decode(encode(frame)), frame)

    def test_single_bit_errors(self):
        for bit in range(len(VECTOR) * 8):
            bad = bytearray(VECTOR)
            bad[bit // 8] ^= 1 << (bit % 8)
            with self.assertRaises(ValueError):
                decode(bytes(bad))

    def test_truncation(self):
        for end in range(len(VECTOR)):
            with self.assertRaises(ValueError):
                decode(VECTOR[:end])

    def test_valid_crc_invalid_structure(self):
        for offset in (0, 2, 3, 5, 8, 9, 10, 17, 18, 20):
            body = bytearray(VECTOR[:-4])
            body[offset] ^= 1
            with self.assertRaises(ValueError):
                decode(bytes(body) + crc32(body).to_bytes(4, "big"))

    def test_input_limits(self):
        for frame in (CHAT._replace(text=""), CHAT._replace(text="x" * 65),
                      CHAT._replace(source="a!"),
                      CHAT._replace(source="PD1XYZ-0"),
                      CHAT._replace(source="PD1XYZ-07"),
                      CHAT._replace(source="PD1XYZ-16"),
                      CHAT._replace(source="pd1xyz-7"),
                      CHAT._replace(text="\n"),
                      CHAT._replace(cq=True), CHAT._replace(message_id=65536)):
            with self.assertRaises(ValueError):
                encode(frame)

