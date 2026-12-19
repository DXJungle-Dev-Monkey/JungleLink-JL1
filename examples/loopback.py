# SPDX-License-Identifier: GPL-3.0-or-later
# DX Jungle (https://dxjungle.nl) & Dev-Monkey • see NOTICE
from jl1 import Broadcast, decode, encode

packet = encode(Broadcast("PD1TWO", "Hallo Jungle!", 0x1234))
print(packet.hex(" "))
message = decode(packet)
print(f"{message.source} > *  {message.text}")
