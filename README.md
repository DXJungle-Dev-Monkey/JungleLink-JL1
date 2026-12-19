![JungleLink JL1 — Radio messaging by DX Jungle and Dev-Monkey](assets/jl1.svg)

[Frame specification](PROTOCOL.md) · [Radio settings](hardware/README.md) · [Changelog](CHANGELOG.md) · [Attribution](NOTICE)

JungleLink carries short text messages over radio. This repository documents the
single-frame broadcast format used by the Monkey Talkie 950 Pro. It includes a
Python encoder, decoder and a known packet you can use to check another implementation.

**Status** · Experimental, wire version 1. This profile covers CHAT and CQ sent to
all listening stations. It stops at the packet boundary. For audio modulation
and reception, see the [handheld modem](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/07a91e522d077ea08d8d00f27ec133f17d4c65ec/crates/ferrite-core/src/jl1.rs).

## Verify a packet

Run from the repository root with Python 3.9 or later. No packages, network
connection or radio are required.

```sh
python3 -m examples.loopback
python3 -m unittest -v
```

The example encodes a broadcast, prints the bytes, then decodes them again.

```text
PD1TWO > *  Hallo Jungle!
```

Compare all 38 bytes with the [reference frame](PROTOCOL.md#reference-frame).
A successful local round trip alone can hide a byte-order error shared by both ends.

## Operating limits

| Field | Handheld broadcast profile |
| --- | --- |
| Source | 2–10 uppercase letters, digits or slash |
| Destination | `*` (all stations) |
| Text | 1–64 printable ASCII characters |
| Delivery | One fragment, no acknowledgement or automatic retry |

Anyone listening can read the message. The CRC detects transmission errors.
It cannot verify who sent a message or confirm delivery.

## Reuse

[DX Jungle](https://dxjungle.nl) and [Dev-Monkey](https://github.com/DXJungle-Dev-Monkey) designed JL1.

Python code is licensed under [GPL-3.0-or-later](LICENSE) with the attribution
term in [NOTICE](NOTICE). Original documentation and graphics are licensed
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When sharing
them, credit both authors, link to the license and indicate changes.
