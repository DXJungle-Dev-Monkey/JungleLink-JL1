![JungleLink JL1 — Radio messaging by DX Jungle and Dev-Monkey](assets/jl1.svg)

[Protocol specification](PROTOCOL.md) · [Server & repeater guide](SERVER.md) · [Radio setup](hardware/README.md) · [Changelog](CHANGELOG.md) · [Attribution](NOTICE)

# JungleLink JL1

**Radio messaging — from a handheld to a PC, without using the internet as the message transport.**

JungleLink (JL1) is an original digital radio protocol developed by DX Jungle and Dev-Monkey. It carries text, station announcements and link checks as short audio packets over radio. A computer, USB sound interface or compatible handheld can participate on the same radio channel. No mesh network or dedicated JL1 server is required for basic radio-to-radio messages.

Try [JungleLink Studio at DX Jungle](https://dxjungle.nl/tech/junglelink-studio.html), or explore the [Monkey Talkie 950 Pro](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro) firmware. Studio is a browser application; its existing DX Jungle login and operator profile are required for Studio TX, but the JL1 radio frames themselves are not transported through the website.

**Status — 21 December 2026:** Experimental, wire version 1. This documentation covers the current Studio feature-branch implementation, including optional server functions and the handheld JL1 Edition baseline. It is not a claim that every feature has been deployed to production or verified on air.

## What JL1 can do today

**The JL1 Studio protocol is not limited to 64 ASCII characters or unacknowledged broadcasts.** Studio supports UTF-8 CHAT messages up to 4096 bytes (up to 180 bytes per fragment, 24 fragments maximum; the UI composer allows 1000 characters), optional directed ACK and up to 8 automatic retransmissions per missing fragment. The separate handheld/Python broadcast profile is limited to 64 printable ASCII characters and has no ACK or automatic retransmission.

| Feature | JungleLink Studio (PC/browser) | Monkey Talkie 950 Pro JL1 Edition |
| --- | --- | --- |
| Broadcast CHAT | TX / RX, UTF-8, fragmentation | TX / RX, short ASCII text |
| Message size | Up to 4096 UTF-8 bytes; 180 bytes per fragment; UI limit 1000 characters | Up to 64 printable ASCII characters for TX |
| CQ / QRV | CQ and chat announcements | CQ and QRV voice-request template |
| HELLO / Beacon | Manual HELLO; optional periodic Beacon | HELLO RX display |
| Directed CHAT | TX / RX, optional ACK | RX display only; no directed TX |
| CONNECT / ACK / BYE | Sessions and selective-repeat delivery | Not implemented |
| PING / PONG | Directed link check, optional automatic reply and SNR report | Not implemented |
| Repeater (RP) | Optional one-hop rebroadcast of received CHAT | Can send/receive compatible short broadcasts; no automatic relay |
| JungleBBS | Planned; reserved types only | Not implemented |

The handheld can display individual long-message fragments and a shortened preview rather than reassemble an entire Studio message. For reliable handheld interoperability use a short broadcast of up to 64 printable ASCII characters from a simple callsign.

## How it works

```mermaid
flowchart LR
    A["Station A: Studio or handheld"] -->|"JL1 audio over radio"| B["Station B: Studio or handheld"]
    B -.->|"PONG / ACK when supported and enabled"| A
    B -->|"Optional Studio RP broadcast"| C["Other listening stations"]
```

- **Broadcast:** send a CHAT or CQ to everyone (`*`). No delivery handshake is needed.
- **Direct chat:** address a particular station. Studio supports an optional acknowledgement and connected sessions; broadcasts are always unconfirmed.
- **Beacon:** periodically announce station identity and locator using HELLO.
- **Ping:** ask one Studio station for a PONG, optionally containing an estimated receive SNR.
- **Repeater:** a Studio station can re-send an eligible received CHAT once as `RP -- original sender: message`. Repeated messages do not repeat again.

See the [server guide](SERVER.md) for settings, timing, examples and troubleshooting.

## Radio and modem

JL1 uses an OFDM-like modem with 43 audio carriers around 516–2484 Hz, forward error correction and three speed modes (Robust BPSK, Normal QPSK and Fast 16-QAM). The same version-1 frame format is used in the Studio and handheld.

Studio can use radio audio over FM or USB/SSB, including a USB sound interface and supported CAT/PTT control; the handheld JL1 Tool uses FM. Acoustic speaker-to-microphone operation is also possible with manual PTT. See [field observations and radio settings](hardware/README.md).

## Verify a packet (Python)

This repository's small dependency-free Python codec is a **broadcast reference**, not the full Studio session/server or audio modem implementation. It deliberately encodes/decodes only the one-frame handheld CHAT/CQ profile.

Run from the repository root with Python 3.9 or later:

```sh
python3 -m examples.loopback
python3 -m unittest -v
```

Example decoded output:

```text
PD1TWO > *  Hallo Jungle!
```

Compare all 38 bytes against the [reference frame](PROTOCOL.md#reference-frame). Further [control-frame examples](PROTOCOL.md#control-frame-examples) illustrate HELLO, PING and PONG, which are outside the Python codec.

| Field | Portable broadcast profile |
| --- | --- |
| TX source | 2–10 uppercase letters, digits or slash |
| Destination | `*` (all stations) |
| TX text | 1–64 printable ASCII characters |
| Delivery | One fragment, no ACK or automatic retry |

## Usage and limitations

- JL1 is plaintext radio traffic. A station identity is not authentication; CRC detects corruption, not spoofing.
- Estimated SNR reports are relative modem measurements, not calibrated S-meter readings.
- Server/repeater defaults are OFF on a fresh page load; automatic radio transmissions need an appropriate setup and operator supervision.
- Listen first, use frequencies and operating modes permitted for your station and test the radio/audio path before enabling automatic TX.
- The BBS adapter, portable acknowledgements and multi-hop routing are not part of today's documented implementation.

## Reuse

[DX Jungle](https://dxjungle.nl) and [Dev-Monkey](https://github.com/DXJungle-Dev-Monkey) designed JL1.

Python code is licensed under [GPL-3.0-or-later](LICENSE) with the attribution term in [NOTICE](NOTICE). Original documentation and graphics are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When sharing them, credit both authors, link to the license and indicate changes.

<!-- Documentation baseline: Studio feature branch 76398f4352ffffcf885c86f13d18e89cd0fd6492; handheld JL1 Edition baseline 92741a02f190da98b237ee654ae37ad56b61ed20. -->
