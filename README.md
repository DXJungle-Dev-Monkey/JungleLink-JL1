![JungleLink JL1 — Radio messaging by DX Jungle and Dev-Monkey](assets/jl1.svg)

# JungleLink JL1

### Radio messaging, built by [DX Jungle](https://dxjungle.nl)

**From a handheld to a PC, from 11 metres to 70 centimetres — text over radio, without using the internet as the message transport.**

JungleLink (JL1) is an original digital radio protocol designed and developed by **[DX Jungle](https://dxjungle.nl)** (Dev-Monkey). Its home is **[dxjungle.nl](https://dxjungle.nl)**: that is where [JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html) runs, where the operator community lives, and where the protocol is being built and tested on real radios. This repository is the public protocol home for other developers: the wire specification, the text conventions every client should follow, a reference codec, and the current state of every implementation.

JL1 carries text, station announcements and link checks as short audio packets over ordinary radio. A browser, an Android phone, a USB sound interface or a compatible handheld can all take part on the same channel — and understand each other, because they speak exactly the same protocol.

> **Origin**
>
> JungleLink (JL1)
> Created and originally developed in 2026 by PD1TWO (Dev-Monkey), founder of DX Jungle, the Netherlands.
> https://dxjungle.nl
>
> See [AUTHORS.md](AUTHORS.md) and [HISTORY.md](HISTORY.md) for the authorship record and project timeline.

[Protocol specification](PROTOCOL.md) · [libjl1 modem library](https://github.com/DXJungle-Dev-Monkey/libjl1) · [Server & repeater guide](SERVER.md) · [Radio setup](hardware/README.md) · [Changelog](CHANGELOG.md) · [Attribution](NOTICE) · [Authors](AUTHORS.md) · [History](HISTORY.md)

**Status — 26 December 2026:** Experimental, wire version 1. JL1 is running today in three implementations (web, handheld firmware, Android), hardware-tested on the Monkey Talkie 950 Pro — including payload encryption (ENC) and the JL5 BBS client — with Studio staging and on-air tests in progress. The header-relay/multihop specification is published in [PROTOCOL.md](PROTOCOL.md#relay--multihop-header-relay) for the Studio/site repeater migration, and station identity now follows the APRS SSID convention (`CALL-7` handheld, bare call = home/SSID 0; see [PROTOCOL.md](PROTOCOL.md#identities)) — specified as the JL1 standard, landing in the next firmware/app builds, with bare-call clients fully interoperable. It is a young protocol moving fast; this page describes what is actually built, and says plainly what is not finished yet.

## The JL1 family

One protocol, three clients and one modem library, one home at [DX Jungle](https://dxjungle.nl):

| Implementation | What it is | Status |
| --- | --- | --- |
| **[JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html)** | Full-featured browser station on dxjungle.nl: CAT/PTT radio control, directed chat with ACK and selective-repeat ARQ, sessions, PING/PONG, beacon, repeater (legacy `RP --`, migrating to header relay), BBS gateway (JL5), server mode | Feature branch; staging and on-air tests running |
| **[Monkey Talkie 950 Pro — JL1 Edition](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro)** | Custom handheld firmware with JL1 as a background decoder, like a pager: the radio stays a normal radio while JL1 listens | **JL1 Chat Edition v1.0.14 live** as the only choice in the [web flasher](https://dxjungle-dev-monkey.github.io/Monkey-Talkie-950-Pro/) |
| **[JL1 Chat (Android)](https://dxjungle-dev-monkey.github.io/JL1-Android/)** | Chat-style mobile client in DX Jungle style, acoustic via phone speaker/microphone next to any handheld, Bluetooth companion to the Monkey Talkie (identity/key stay in the radio) | **v0.2.24 public** (GPL-3.0-or-later + backlink to dxjungle.nl), bilingual download page |
| **[libjl1](https://github.com/DXJungle-Dev-Monkey/libjl1)** | Official standalone C modem library: the JL1 modem + protocol core with a stable C API, continuous streaming decoder (arbitrary PCM blocks, decode callback) for embedding in WSJT-X-style programs, FLDigi, SDR++, GNU Radio, Raspberry Pi and embedded hardware | **v0.1.0-alpha public** (GPL-3.0-or-later + §7(b) attribution), cross-validated with Studio both directions, CI green on Linux/Windows/ARM64 |

## What JL1 can do today

### On the handheld — a decoder that never gets in the way

The Monkey Talkie 950 Pro JL1 Edition treats JL1 the way good firmware treats a pager: **in the background**. Enable the decoder (MENU 0 4 7) and slot C parks on the JL1 frequency — 434.750 MHz FM by default — speaker muted, raw audio to the decoder, while the radio keeps working as a normal three-VFO handheld. Messages land in the event log with a badge and a toast; voice always wins the audio route.

- **PTT menu** on the JL1 slot: event log, free text, CQ, and **Quick Send** — 16 ready-made templates (`QRV VOICE`, `QSL`, `PSE REPEAT`, … `BEER TIME`) with your full station identity (`CALL-7`) added automatically, a persistent favourite that PTT sends directly.
- **Station identity `CALL-7`:** the handheld adopts the APRS SSID convention — SSID 7 (handheld) by default from JL1's own firmware SSID setting (APRS-style numbering, fully separate from APRS), so the radio and the home station no longer collide as duplicate callsigns. The full identity travels in frame header, message prefix and ACK source; directed messages to `CALL-7` *or* to the bare call are auto-ACKed from `CALL-7` (alias rule), also while the decoder runs in the background. Broadcasts are never ACKed.
- **Full message text** in the event log (up to 256 characters, paged in detail — no silent truncation), directed messages shown as `SRC > DST` to everyone who hears them.
- **Any frequency the radio can transmit on:** 18–64 MHz (11 m, 10 m, 6 m and everything between), 136–174, 200–260 and 400–520 MHz. Type it, tune it, or use the 29.600 MHz 10 m preset. Below 64 MHz transmit power starts Low, as the radio itself prescribes.
- **HF receive:** listen for JL1 across the full HF range in SSB/AM, like SSTV reception (receive-only — the handheld has no SSB transmitter, so no ACK from HF).
- **Send location:** Off / Grid / Grid+GPS. Grid first, GPS coordinates as an optional extra — see the text convention below.
- **Payload encryption (ENC, default off):** only the message words are encrypted (ChaCha20-Poly1305); callsign/grid stay readable so identification, ACKs and PSK Reporter keep working. Wrong/no key shows `[encrypted]`, never gibberish. ⚠ Encrypted traffic may not be allowed on amateur/PMR/CB bands in many countries — see [PROTOCOL.md](PROTOCOL.md#payload-encryption-jl1-enc).
- **UTF-8/emoji** text, heard-stations list, CW decode/Fox hunt/Message card.
- **P2000 FLEX** remains the default decoder on fresh setups; JL1 and the pager share slot C, so one runs at a time and switching is always named, never silently deaf.

### In the browser — a complete station

[JungleLink Studio on dxjungle.nl](https://dxjungle.nl/tech/junglelink-studio.html) is the full station: it puts the radio on frequency via CAT, keys PTT, and runs the complete protocol. Studio TX uses the operator's existing DX Jungle login and profile; the JL1 frames themselves travel over radio, never through the website.

- **Broadcast and directed chat:** UTF-8 messages up to 4096 bytes, fragmented at 180 bytes per fragment (24 fragments maximum; composer limit 1000 characters).
- **Reliable delivery when you ask for it:** optional ACK with a received-fragment bitmap and selective-repeat retransmission of only the missing fragments, up to 8 retries each. Broadcasts stay unconfirmed, as broadcasts should.
- **Sessions:** CONNECT / CONNECT_ACK / BYE for directed conversations.
- **PING / PONG** link checks with an estimated SNR report, optional automatic reply.
- **Beacon:** periodic HELLO announcements with identity, grid and capabilities.
- **Server mode and repeater:** a Studio station can answer pings, beacon, and repeat eligible broadcast chat. Current builds transmit the legacy `RP -- sender: message` text prefix; the published [header-relay spec](PROTOCOL.md#relay--multihop-header-relay) (original frame + RELAYED/EXT_TRAILER trailer, hop count/limit, path) is the migration target, with legacy RP staying parseable. Defaults are OFF; automatic TX is always an explicit operator choice.
- **ENC in Studio** must match the firmware/app byte for byte (same PBKDF2 parameters, AAD, nonce rules and test vector in PROTOCOL.md) — that is the current site-side work item.
- **JungleBBS gateway (JL5):** a home station offers a **public BBS room** over JL1 (kinds `0xB/0xC/0xD`): anyone who hears the station connects over the ether, reads the room and leaves a message — no internet, grant, login or pairing, identity is a claim, ENC off, traffic readable. See [PROTOCOL.md](PROTOCOL.md#jl5-public-room-protocol-public1).
- **FM and SSB:** the modem fits both. A 434.750 MHz FM preset and acoustic speaker-to-microphone operation are supported alongside CAT/PTT sound-interface setups.

### On Android — chat in your pocket

JL1 Chat brings the same protocol to the phone in a familiar chat layout, in DX Jungle style: broadcast channel and directed chats, heard stations, the same 16 Quick Send templates, ACK status (green check) per message, scope/waterfall, emoji, ENC settings and a BBS tab (JL5 via radio gateway + separate internet BBS). It works acoustically — phone speaker and microphone next to any old handheld — and as a Bluetooth companion to the Monkey Talkie, where identity, grid/GPS and the ENC key stay in the radio and the app is screen + keyboard. Public since 23 December 2026: [download page](https://dxjungle-dev-monkey.github.io/JL1-Android/) (English + Dutch), GPL-3.0-or-later with a required backlink/credits to [dxjungle.nl](https://dxjungle.nl).

## Callsign and grid travel inside the message

Every JL1 client follows the same text convention, specified in [PROTOCOL.md](PROTOCOL.md#callsign-and-grid-inside-the-message-text):

```text
CQ PD1XYZ-7 JO22NC
CQ PD1XYZ-7 JO22NC 52.0907N 5.1214E
PD1XYZ-7 QRV VOICE JO22NC
PD1XYZ QRV VOICE JO22NC
```

Full station identity first (handheld `PD1XYZ-7`, home station bare `PD1XYZ` = SSID 0), Maidenhead grid last, GPS coordinates as an optional, more precise extra. Location is **opt-in and off by default** in every implementation. `PD1XYZ` and `PD1XYZ-7` are different stations — separate heard entries and chat threads, same operator — and a relayed message is always plotted as its originator (`PD1XYZ-7`), never as the repeater that repeated it; the repeater shows only as ↻ via detail, unless it also beacons/chats as a station in its own right.

Why in the text, when the frame header already carries the sender? Because heard lists, event logs and exports store message text. PSK Reporter reporting needs the callsign and grid of every station heard; distance and bearing between heard beacons need the grid from both ends. In the text, that identity survives storage, forwarding and export — readable by old clients, parseable by new ones. A UI may suppress system information and show messages only; the data stays in the message, available for heard lists, distance calculation and reporting whether the screen shows it or not.

**PSK Reporter reporting works.** JungleLink Studio reports heard JL1 stations to [PSK Reporter](https://pskreporter.info) as mode **JL1**, using the callsign and grid from this convention, and the spots appear live on the PSK Reporter map. First confirmed spot, 22 December 2026 on 27.250 MHz (11 m), software DXJUNGLE.NL — shown as an active JL1 monitor on 11 m. The handheld itself does not report directly (it has no internet connection); reporting is done by the Studio/gateway station that hears it. Distance and bearing between heard beacons remain planned.

## The modem in one paragraph

JL1 is an OFDM audio modem: 43 carriers between roughly 516 and 2484 Hz, 8 of them pilots, rate-1/2 constraint-length-7 convolutional FEC with soft Viterbi decoding, interleaving and scrambling, Schmidl–Cox synchronisation with carrier-frequency-offset correction. Three speeds — **Robust** BPSK, **Normal** QPSK, **Fast** 16-QAM — trade throughput against weak-signal margin on the same waveform, in FM and SSB alike. The frame format adds fragmentation, directed addressing, ACK bitmaps with SNR/speed advice, optional payload encryption (flag `0x10`), header relay with an extension trailer (flags `0x20`/`0x40`) and BBS kinds `0xB/0xC/0xD` for the JungleBBS gateway. Full details: [PROTOCOL.md](PROTOCOL.md).

```mermaid
flowchart LR
    A["Handheld: Monkey Talkie JL1 Edition"] -->|"JL1 audio over radio"| B["Studio on dxjungle.nl"]
    B -.->|"ACK / PONG"| A
    C["JL1 Chat on Android"] -->|"acoustic or Bluetooth"| A
    B -->|"optional relay (header + trailer)"| D["Other listening stations"]
```

## On-air field tests

**27 December 2026 — 20 m HF USB-D (14.262 MHz):** Yaesu FT-991A transmitting to the Maasbree WebSDR in the Netherlands. Robust at a nominal 5 W decoded 9/9 broadcasts; Normal decoded 0/9 at 5 W and 0/9 at 20 W. The WebSDR audio contains the unsuccessful Normal transmissions as well. These are observations from one local path and a small sample, not a general sensitivity or range claim.

[Read the field-test report, methodology and limitations](docs/field-tests/2026-12-27-20m-usb.md).

## Quick start

**With a Monkey Talkie 950 Pro:** open the [web flasher](https://dxjungle-dev-monkey.github.io/Monkey-Talkie-950-Pro/), choose **JL1 Chat Edition**, flash, then MENU 0 4 7 to enable the decoder. Settings and calibration are never written by an update. PTT on the JL1 slot opens the message menu.

**With a PC and radio:** open [JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html), sign in with your DX Jungle profile, pick frequency and audio/CAT setup, start RX, and send a short broadcast. See the [server guide](SERVER.md) and [radio setup notes](hardware/README.md).

**As a developer:** read [PROTOCOL.md](PROTOCOL.md), then verify a packet with the dependency-free Python reference codec in this repository (Python 3.9+):

```sh
python3 -m examples.loopback
python3 -m unittest -v
```

```text
PD1XYZ > *  Hallo Jungle!
```

Compare all 38 bytes against the [reference frame](PROTOCOL.md#reference-frame). The Python codec deliberately implements the strict single-frame broadcast profile; the full session/ARQ behaviour lives in Studio and is specified in PROTOCOL.md.

## For developers

JL1 is built to be implemented by others. If you write a client — web, Android, firmware, desktop — these are the agreements that keep every station mutually intelligible:

- **Embed the modem:** [libjl1](https://github.com/DXJungle-Dev-Monkey/libjl1) is the official standalone C library (stable C API, streaming 12 kHz PCM in arbitrary block sizes with a decode callback, examples for C and Python). Start there instead of reimplementing the waveform; this repository remains the normative wire specification.
- **Wire version 1** frame format, modem parameters and payload layouts: [PROTOCOL.md](PROTOCOL.md).
- **Station identity (SSID):** `CALL[-SSID][@QUALIFIER]`, APRS SSID 0–15, SSID 0 written as the bare call, `-7` handheld default, strict canonical validation (no `-0`, no leading zeros, nothing above `-15`). Full identity everywhere — header src/dst, text/ENC prefix, ENC AAD, ACK source, BBS frames, relay trailer (ORIGIN/LAST_RELAY/PATH/GATEWAY). Bare-call directed traffic is answered by the SSID station from its full identity (alias rule); old bare-call clients keep working. See [PROTOCOL.md](PROTOCOL.md#identities) for the SSID table (APRS meanings vs JL1 proposals for repeater/gateway/BBS).
- **Text convention:** full identity first, grid last, GPS optional, location opt-in and off by default, parsing rules that never reject a message for a missing grid. Same formats everywhere, so a station heard by the web tool, a phone and a handheld yields the same identity, grid, distance and report.
- **Handheld profile:** short printable-ASCII broadcasts, directed auto-ACK, no sessions — the interoperable subset every client should at minimum understand.
- **ENC:** flag `0x10`, ChaCha20-Poly1305, PBKDF2-HMAC-SHA256 (salt `JL1 payload encryption v1`, 8,192 iterations), readable callsign/grid prefix, exact AAD/nonce rules and a shared test vector — [PROTOCOL.md](PROTOCOL.md#payload-encryption-jl1-enc). Default off, with the legal warning shown at the switch.
- **Relay:** re-send the original frame with RELAYED/EXT_TRAILER and a TLV trailer; never rewrite `src`, `dst` or the core. Directed CHAT keeps its `dst` through a repeater and the endpoint's ACK may be relayed back (a repeater never originates an ACK). Clients plot the **originator**, never the repeater — no heard entry, chat peer or PSK spot for a repeater on the strength of relaying alone. Legacy `RP --` stays parseable during migration — [PROTOCOL.md](PROTOCOL.md#relay--multihop-header-relay).
- **BBS (JL5):** public offgrid room (`public1`): kinds `0xB/0xC/0xD`, JSON connect/welcome/cmd/resp, trailer-carried ORIGIN/GATEWAY/SESSION_BINDING/ROLE (full identities incl. SSID), **no grant/login/pairing required** (HTTPS grant flow is legacy/optional only), identity claim-only, ENC off, replies to the visitor's exact `CALL-7` — never strip the SSID. Authenticated sessions (`auth1`) are a reserved later extension. Codex work order: [CODEX-HANDOFF-ENC-RELAY.md](CODEX-HANDOFF-ENC-RELAY.md#first-for-codex-jl5-public-offgrid-bbs-room-public1--build-this).
- **Honesty rules:** identity is a claim, not authentication; CRC detects corruption, not spoofing; received text is never executed as a command.

## Status and roadmap

**Proven on hardware / live:** PSK Reporter spots for mode JL1 via Studio (27.250 MHz, 22 December 2026); Monkey Talkie TX/RX, background decoding, Quick Send, directed auto-ACK, full event-log text, P2000-default behaviour, flashing via the web flasher; JL1 Chat Edition v1.0.14 + JL1 Chat v0.2.24 with UTF-8/emoji and ENC (key set via Android into the radio, encrypted TX, ENC on/off) hardware-verified 25 December 2026; Bluetooth send/receive between app and radio.

**In test now:** Studio staging and two-station on-air tests; JL1 on 11 m/10 m and HF SSB reception; grid/GPS location sending; JL5 BBS live gateway/on-air test (client shipped in the app, Audio mode; Bluetooth BBS needs the specified firmware extension).

**Planned, in order:** SSID identity (`CALL-7`) in firmware/app + Studio/site acceptance (spec + SSID table in PROTOCOL.md, handoff in [CODEX-HANDOFF-ENC-RELAY.md](CODEX-HANDOFF-ENC-RELAY.md)) → ENC + header-relay migration in Studio/site, originator plotting included → directed/ACK relay phase → live JL5 public-room gateway test + Bluetooth BBS firmware extension → beacons → heard-list distance/bearing between heard beacons → possible repeater function in the handheld firmware on the same header-relay spec.

JL1 is experimental. Frequencies, presets and defaults in the clients are starting points, not allocations or permissions: listen first, and transmit only where your licence and local rules allow. Automatic transmissions need an appropriate setup and operator supervision.

## Credits

JungleLink (JL1)
Created and originally developed in 2026 by PD1TWO (Dev-Monkey), founder of DX Jungle, the Netherlands.
https://dxjungle.nl

**JungleLink JL1 is developed by [DX Jungle](https://dxjungle.nl) — Dev-Monkey.** The protocol, JungleLink Studio, the Monkey Talkie JL1 Edition firmware and JL1 Chat all come from the DX Jungle project; [dxjungle.nl](https://dxjungle.nl) is its home and the place to try it, follow it and join the operators testing it on air.

Python code in this repository is licensed under [GPL-3.0-or-later](LICENSE) with the attribution term in [NOTICE](NOTICE). Original documentation and graphics are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When sharing them, credit **DX Jungle (dxjungle.nl)** and Dev-Monkey, link to the license and indicate changes.

*Keep things Monkey Proof.* 🍌
