![JungleLink JL1 — Radio messaging by DX Jungle and Dev-Monkey](assets/jl1.svg)

# JungleLink JL1

### Radio messaging, built by [DX Jungle](https://dxjungle.nl)

**From a handheld to a PC, from 11 metres to 70 centimetres — text over radio, without using the internet as the message transport.**

JungleLink (JL1) is an original digital radio protocol designed and developed by **[DX Jungle](https://dxjungle.nl)** (Dev-Monkey). Its home is **[dxjungle.nl](https://dxjungle.nl)**: that is where [JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html) runs, where the operator community lives, and where the protocol is being built and tested on real radios. This repository is the public protocol home for other developers: the wire specification, the text conventions every client should follow, a reference codec, and the current state of every implementation.

JL1 carries text, station announcements and link checks as short audio packets over ordinary radio. A browser, an Android phone, a USB sound interface or a compatible handheld can all take part on the same channel — and understand each other, because they speak exactly the same protocol.

[Protocol specification](PROTOCOL.md) · [Server & repeater guide](SERVER.md) · [Radio setup](hardware/README.md) · [Changelog](CHANGELOG.md) · [Attribution](NOTICE)

**Status — 22 December 2026:** Experimental, wire version 1. JL1 is running today in three implementations (web, handheld firmware, Android), hardware-tested on the Monkey Talkie 950 Pro, with Studio staging and on-air tests in progress. It is a young protocol moving fast; this page describes what is actually built, and says plainly what is not finished yet.

## The JL1 family

One protocol, three clients, one home at [DX Jungle](https://dxjungle.nl):

| Implementation | What it is | Status |
| --- | --- | --- |
| **[JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html)** | Full-featured browser station on dxjungle.nl: CAT/PTT radio control, directed chat with ACK and selective-repeat ARQ, sessions, PING/PONG, beacon, one-hop repeater, server mode | Feature branch; staging and on-air tests running |
| **[Monkey Talkie 950 Pro — JL1 Edition](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro)** | Custom handheld firmware with JL1 as a background decoder, like a pager: the radio stays a normal radio while JL1 listens | **v1.0.9 live** in the [web flasher](https://dxjungle-dev-monkey.github.io/Monkey-Talkie-950-Pro/), beside pinned Stable v1.0.5 |
| **JL1 Chat (Android)** | Chat-style mobile client in DX Jungle style, acoustic via phone speaker/microphone next to any handheld, Bluetooth companion to the Monkey Talkie in development | Private repository; acoustic and install testing in progress |

## What JL1 can do today

### On the handheld — a decoder that never gets in the way

The Monkey Talkie 950 Pro JL1 Edition treats JL1 the way good firmware treats a pager: **in the background**. Enable the decoder (MENU 0 4 7) and slot C parks on the JL1 frequency — 434.750 MHz FM by default — speaker muted, raw audio to the decoder, while the radio keeps working as a normal three-VFO handheld. Messages land in the event log with a badge and a toast; voice always wins the audio route.

- **PTT menu** on the JL1 slot: event log, free text, CQ, and **Quick Send** — 16 ready-made templates (`QRV VOICE`, `QSL`, `PSE REPEAT`, … `BEER TIME`) with your callsign added automatically, a persistent favourite that PTT sends directly.
- **Auto-ACK** for directed messages addressed to your callsign — also while the decoder runs in the background. Broadcasts are never ACKed.
- **Full message text** in the event log (up to 256 characters, paged in detail — no silent truncation), directed messages shown as `SRC > DST` to everyone who hears them.
- **Any frequency the radio can transmit on:** 18–64 MHz (11 m, 10 m, 6 m and everything between), 136–174, 200–260 and 400–520 MHz. Type it, tune it, or use the 29.600 MHz 10 m preset. Below 64 MHz transmit power starts Low, as the radio itself prescribes.
- **HF receive:** listen for JL1 across the full HF range in SSB/AM, like SSTV reception (receive-only — the handheld has no SSB transmitter, so no ACK from HF).
- **Send location:** Off / Grid / Grid+GPS. Grid first, GPS coordinates as an optional extra — see the text convention below.
- **P2000 FLEX** remains the default decoder on fresh setups; JL1 and the pager share slot C, so one runs at a time and switching is always named, never silently deaf.

### In the browser — a complete station

[JungleLink Studio on dxjungle.nl](https://dxjungle.nl/tech/junglelink-studio.html) is the full station: it puts the radio on frequency via CAT, keys PTT, and runs the complete protocol. Studio TX uses the operator's existing DX Jungle login and profile; the JL1 frames themselves travel over radio, never through the website.

- **Broadcast and directed chat:** UTF-8 messages up to 4096 bytes, fragmented at 180 bytes per fragment (24 fragments maximum; composer limit 1000 characters).
- **Reliable delivery when you ask for it:** optional ACK with a received-fragment bitmap and selective-repeat retransmission of only the missing fragments, up to 8 retries each. Broadcasts stay unconfirmed, as broadcasts should.
- **Sessions:** CONNECT / CONNECT_ACK / BYE for directed conversations.
- **PING / PONG** link checks with an estimated SNR report, optional automatic reply.
- **Beacon:** periodic HELLO announcements with identity, grid and capabilities.
- **Server mode and one-hop repeater:** a Studio station can answer pings, beacon, and re-broadcast eligible chat once as `RP -- sender: message`. Defaults are OFF; automatic TX is always an explicit operator choice.
- **FM and SSB:** the modem fits both. A 434.750 MHz FM preset and acoustic speaker-to-microphone operation are supported alongside CAT/PTT sound-interface setups.

### On Android — chat in your pocket

JL1 Chat brings the same protocol to the phone in a familiar chat layout, in DX Jungle style: broadcast channel and directed chats, heard stations, the same 16 Quick Send templates, ACK status per message. It works acoustically — phone speaker and microphone next to any old handheld — and a Bluetooth companion link to the Monkey Talkie is in development. The repository is private for now; the app is being proven on real hardware before it goes wider.

## Callsign and grid travel inside the message

Every JL1 client follows the same text convention, specified in [PROTOCOL.md](PROTOCOL.md#callsign-and-grid-inside-the-message-text):

```text
CQ PD1TWO JO22NC
CQ PD1TWO JO22NC 52.0907N 5.1214E
PD1TWO QRV VOICE JO22NC
```

Callsign first, Maidenhead grid last, GPS coordinates as an optional, more precise extra. Location is **opt-in and off by default** in every implementation.

Why in the text, when the frame header already carries the sender? Because heard lists, event logs and exports store message text. PSK Reporter reporting needs the callsign and grid of every station heard; distance and bearing between heard beacons need the grid from both ends. In the text, that identity survives storage, forwarding and export — readable by old clients, parseable by new ones. A UI may suppress system information and show messages only; the data stays in the message, available for heard lists, distance calculation and reporting whether the screen shows it or not.

**PSK Reporter reporting works.** JungleLink Studio reports heard JL1 stations to [PSK Reporter](https://pskreporter.info) as mode **JL1**, using the callsign and grid from this convention, and the spots appear live on the PSK Reporter map. First confirmed spot, 22 December 2026: monitor **19PD12** (JO31BG) on 27.250 MHz (11 m), software DXJUNGLE.NL, heard **19PD01** — shown as an active JL1 monitor on 11 m. The handheld itself does not report directly (it has no internet connection); reporting is done by the Studio/gateway station that hears it. Distance and bearing between heard beacons remain planned.

## The modem in one paragraph

JL1 is an OFDM audio modem: 43 carriers between roughly 516 and 2484 Hz, 8 of them pilots, rate-1/2 constraint-length-7 convolutional FEC with soft Viterbi decoding, interleaving and scrambling, Schmidl–Cox synchronisation with carrier-frequency-offset correction. Three speeds — **Robust** BPSK, **Normal** QPSK, **Fast** 16-QAM — trade throughput against weak-signal margin on the same waveform, in FM and SSB alike. The frame format adds fragmentation, directed addressing, ACK bitmaps with SNR/speed advice, and reserved types for the planned JungleBBS gateway. Full details: [PROTOCOL.md](PROTOCOL.md).

```mermaid
flowchart LR
    A["Handheld: Monkey Talkie JL1 Edition"] -->|"JL1 audio over radio"| B["Studio on dxjungle.nl"]
    B -.->|"ACK / PONG"| A
    C["JL1 Chat on Android"] -->|"acoustic or Bluetooth"| A
    B -->|"optional one-hop RP"| D["Other listening stations"]
```

## Quick start

**With a Monkey Talkie 950 Pro:** open the [web flasher](https://dxjungle-dev-monkey.github.io/Monkey-Talkie-950-Pro/), choose **JL1 Edition**, flash, then MENU 0 4 7 to enable the decoder. The flasher also accepts a local `.ffw` test build and can recover an interrupted update — settings and calibration are never written. PTT on the JL1 slot opens the message menu.

**With a PC and radio:** open [JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html), sign in with your DX Jungle profile, pick frequency and audio/CAT setup, start RX, and send a short broadcast. See the [server guide](SERVER.md) and [radio setup notes](hardware/README.md).

**As a developer:** read [PROTOCOL.md](PROTOCOL.md), then verify a packet with the dependency-free Python reference codec in this repository (Python 3.9+):

```sh
python3 -m examples.loopback
python3 -m unittest -v
```

```text
PD1TWO > *  Hallo Jungle!
```

Compare all 38 bytes against the [reference frame](PROTOCOL.md#reference-frame). The Python codec deliberately implements the strict single-frame broadcast profile; the full session/ARQ behaviour lives in Studio and is specified in PROTOCOL.md.

## For developers

JL1 is built to be implemented by others. If you write a client — web, Android, firmware, desktop — these are the agreements that keep every station mutually intelligible:

- **Wire version 1** frame format, modem parameters and payload layouts: [PROTOCOL.md](PROTOCOL.md).
- **Text convention:** callsign first, grid last, GPS optional, location opt-in and off by default, parsing rules that never reject a message for a missing grid. Same formats everywhere, so a station heard by the web tool, a phone and a handheld yields the same callsign, grid, distance and report.
- **Handheld profile:** short printable-ASCII broadcasts, directed auto-ACK, no sessions — the interoperable subset every client should at minimum understand.
- **Honesty rules:** identity is a claim, not authentication; CRC detects corruption, not spoofing; received text is never executed as a command. The optional public BBS profile authenticates separately; [its experimental contract](docs/PUBLIC-BBS-V1.md) is implemented in Studio staging. Clients without that adapter still ignore those types.


## Studio → Android implementation handoff

The next JL1 Chat build can use the [public BBS + VOX build plan](docs/STUDIO-ANDROID-HANDOFF.md), [public BBS wire/HTTP contract](docs/PUBLIC-BBS-V1.md) and [VOX sample algorithm](docs/VOX-LEAD-V1.md). Studio implements the public room in staging; native Android BBS is **not implemented by this documentation update**. Private radio mail and offline store/forward remain future work.

Shared [public fixtures](docs/fixtures/studio-handoff-v1.json), an [executable VOX reference](examples/vox-lead-reference.mjs) and offline Python/Node validators let another implementation check exact samples, fragmented B/C messages and D ACKs without a radio or real account. Documentation is based on Studio commit `bd1b5d743bd2c3bd1684df4c09b55b3c1af85064`.

## Status and roadmap

**Proven on hardware / live:** PSK Reporter spots for mode JL1 via Studio (19PD12 hearing 19PD01 on 27.250 MHz, 22 December 2026); Monkey Talkie TX/RX, background decoding, Quick Send, directed auto-ACK, full event-log text, P2000-default behaviour, flashing via the web flasher including interrupted-update recovery.

**In test now:** Studio staging and two-station on-air tests; JL1 on 11 m/10 m and HF SSB reception; grid/GPS location sending; JL1 Chat installation and acoustic operation.

**Planned, in order:** finish Studio on-air verification → native public JungleBBS clients (Studio staging now has a public-room gateway; app/firmware and on-air validation remain pending) → beacons → heard-list grid parsing with distance/bearing between heard beacons → Bluetooth companion between JL1 Chat and the Monkey Talkie.

JL1 is experimental. Frequencies, presets and defaults in the clients are starting points, not allocations or permissions: listen first, and transmit only where your licence and local rules allow. Automatic transmissions need an appropriate setup and operator supervision.

## Credits

**JungleLink JL1 is developed by [DX Jungle](https://dxjungle.nl) — Dev-Monkey.** The protocol, JungleLink Studio, the Monkey Talkie JL1 Edition firmware and JL1 Chat all come from the DX Jungle project; [dxjungle.nl](https://dxjungle.nl) is its home and the place to try it, follow it and join the operators testing it on air.

Python code in this repository is licensed under [GPL-3.0-or-later](LICENSE) with the attribution term in [NOTICE](NOTICE). Original documentation and graphics are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When sharing them, credit **DX Jungle (dxjungle.nl)** and Dev-Monkey, link to the license and indicate changes.

*Keep things Monkey Proof.* 🍌
