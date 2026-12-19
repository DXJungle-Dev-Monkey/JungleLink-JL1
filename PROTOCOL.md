# JL1 broadcast frame

This profile describes the bytes passed to the modem. All multibyte integers
are unsigned and big-endian. Offsets start at zero. Let **S** be the source
length and **T** the text length, both measured in bytes.

| Offset | Bytes | Field | Value |
| ---: | ---: | --- | --- |
| 0 | 2 | Magic | `4A 4C` (JL) |
| 2 | 1 | Version and type | `14` CHAT or `15` CQ in hex |
| 3 | 1 | Flags | `02` |
| 4 | 2 | Session | Zero |
| 6 | 2 | Message ID | CHAT 0–65535, CQ zero |
| 8 | 2 | Fragment index and count | `00 01` |
| 10 | 1 | S | 2–10 |
| 11 | S | Source | ASCII A–Z, 0–9 or slash |
| 11 + S | 2 | Destination length and address | `01 2A` |
| 13 + S | 2 | T | 1–64 |
| 15 + S | T | Text | ASCII 0x20 through 0x7E |
| 15 + S + T | 4 | CRC | CRC-32/ISO-HDLC over all preceding bytes |

The total length is 19 + S + T bytes. Reject trailing data, invalid lengths
and unexpected field values. The CRC uses reflected polynomial `EDB88320`,
initial state `FFFFFFFF` and final XOR `FFFFFFFF`. Write its result most
significant byte first.

## Reference frame

CHAT from PD1TWO to all stations, ID 0x1234, payload `Hallo Jungle!`.

```text
4a 4c 14 02 00 00 12 34 00 01 06 50 44 31 54 57
4f 01 2a 00 0d 48 61 6c 6c 6f 20 4a 75 6e 67 6c
65 21 a8 c0 17 f0
```

The CRC is `A8C017F0`. The [public Monkey Talkie test](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/07a91e522d077ea08d8d00f27ec133f17d4c65ec/crates/ferrite-core/tests/jl1.rs)
provides the comparison bytes. This profile does not specify directed traffic,
session negotiation, audio timing or multi-fragment reassembly.
