# JungleLink JL1 — protocol specification

Wire version **1** (experimental) · Documentation updated 21 December 2026

This document describes the common JL1 frame, the extended Studio profile and the intentionally narrower handheld broadcast profile. A compatible frame is one payload packet passed to the audio modem; repeating, sessions and acknowledgement policies run above that boundary. See [SERVER.md](SERVER.md) for operating behaviour.

## Physical layer overview

JL1 has an OFDM-like audio waveform, designed to fit approximately 2 kHz of audio bandwidth in an SSB or FM radio path.

| Parameter | Value |
| --- | --- |
| Sample rate | 12,000 samples/s, mono |
| FFT / cyclic prefix | 256 / 64 samples |
| Symbol duration | 320 samples (26.667 ms) |
| Carrier spacing | 46.875 Hz |
| Active FFT bins | 11–53 (515.625–2484.375 Hz) |
| Carriers | 43: 8 pilots, 35 data |
| FEC | Rate 1/2, constraint length 7 convolutional code (133/171 octal), six zero tail bits, soft Viterbi decoding |
| Packet processing | Block interleaving (35 columns), deterministic scrambling |
| Modem packet | 1–512 bytes, including the complete JL1 frame |

| Speed ID | Mode | Data modulation | Coded bits per symbol |
| ---: | --- | --- | ---: |
| 0 | Robust | BPSK | 35 |
| 1 | Normal | QPSK | 70 |
| 2 | Fast | Gray-coded 16-QAM | 140 |

A packet begins with two preamble symbols: the first activates only bins divisible by four to enable timing/frequency estimation; the second supplies known symbols for channel estimation. Three robust BPSK header symbols follow, then the payload symbols at the indicated speed. Pilots support channel/phase tracking. Short quiet guards and shaped edges bracket audio TX.

The robust modem header contains 40 information bits, covered by the same FEC/interleaving:

| Bits (MSB first) | Field |
| --- | --- |
| 0–7 | Magic `0x4A` |
| 8–9 | Speed ID |
| 10–21 | Packet byte length (1–512) |
| 22–23 | Reserved, zero |
| 24–39 | CRC-16/CCITT over first 3 header bytes (polynomial 0x1021, initial 0xFFFF) |

This overview is not a complete bit-exact waveform implementation guide. The public [handheld modem](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/92741a02f190da98b237ee654ae37ad56b61ed20/crates/ferrite-core/src/jl1.rs), with [PCM compatibility fixtures](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/92741a02f190da98b237ee654ae37ad56b61ed20/tools/test-data/jl1), provides implementation details and test audio. Simulated loopback figures must not be interpreted as guaranteed RF range or weak-signal performance.

## Common frame format

All multi-byte integers are unsigned big-endian unless noted. Offsets start at zero. Let **S** be source length, **D** destination length and **P** payload length, in bytes.

| Offset | Bytes | Field | Value |
| ---: | ---: | --- | --- |
| 0 | 2 | Magic | `4A 4C` (JL) |
| 2 | 1 | Version and type | High nibble 1; low nibble type (below) |
| 3 | 1 | Flags | Bit mask |
| 4 | 2 | Session ID | 0 = no session |
| 6 | 2 | Message ID | Sender's 16-bit identifier; normally 0 for control frames |
| 8 | 1 | Fragment index | Zero-based |
| 9 | 1 | Fragment count | 1–24 |
| 10 | 1 | S | Source byte length |
| 11 | S | Source | Station identity |
| 11 + S | 1 | D | Destination byte length |
| 12 + S | D | Destination | Station identity, `*` or `@GROUP` |
| 12 + S + D | 2 | P | Payload byte length |
| 14 + S + D | P | Payload | Type-dependent data |
| 14 + S + D + P | 4 | CRC | CRC-32/ISO-HDLC over all preceding bytes |

Total length: **18 + S + D + P bytes**. The entire frame must fit the modem's 512-byte packet limit. Validate magic, supported version, CRC, exact lengths, identities and fragment ranges before processing; reject an invalid index/count or malformed frame. CRC uses reflected polynomial `EDB88320`, initial state `FFFFFFFF`, final XOR `FFFFFFFF`; the result is serialized most significant byte first.

### Identities

Studio normalizes identities to uppercase. A station is 2–16 characters from A–Z, 0–9 or slash, optionally followed by `@` and 1–20 characters from A–Z, 0–9, underscore, dot or hyphen; the complete identity is at most 32 bytes. A group destination starts with `@`, and `*` addresses everyone. A source must be a station, not a group or wildcard.

Examples: `PD1TWO`, `19PD12`, `PD1TWO@19PD12`, `@JUNGLE`. Studio can match its TX identity, profile callsign and Jungle ID (including the combined identity) when receiving directed traffic. Current automatic TX choice is the callsign for amateur-band presets/ranges and the Jungle ID otherwise; a valid manual identity can override this. Matching is not authentication.

### Flags

| Mask | Meaning |
| --- | --- |
| `01` | ACK requested |
| `02` | Broadcast/group |
| `04` | Retransmission |
| `08` | More fragments follow |

Broadcast and group messaging never request ACK. Reserved bits should not trigger action.

### Message types

| Type nibble | Header byte | Name / purpose |
| ---: | ---: | --- |
| 1 | `11` | HELLO — station announcement, also used for Beacon |
| 2 | `12` | CONNECT — directed session request |
| 3 | `13` | CONNECT_ACK — session acceptance |
| 4 | `14` | CHAT — text fragment, broadcast or directed |
| 5 | `15` | CQ — broadcast call text |
| 6 | `16` | ACK — selective-repeat fragment acknowledgement |
| 7 | `17` | BYE — end session |
| 8 | `18` | PING — directed link check |
| 9 | `19` | PONG — reply, optionally with received SNR |
| B | `1B` | Reserved BBS request |
| C | `1C` | Reserved BBS response |
| D | `1D` | Reserved BBS mail |

There is no separate Beacon or Repeater type. Beacon is a HELLO broadcast; RP is a new ordinary CHAT broadcast with a text prefix. Other types are unassigned/reserved; current Studio displays activity from unknown/reserved frames without automatically executing or answering them.

## Payload formats

### CHAT and CQ

CHAT uses UTF-8 text. Studio allows up to 180 bytes per CHAT fragment, 4096 bytes per reassembled message and up to 24 fragments. The Studio composer has a 1000-character limit. CQ is UTF-8 broadcast text, without a session or required ACK. For the portable reference profile, use the smaller limits specified below.

### HELLO / CONNECT / CONNECT_ACK

| Payload offset | Bytes | Field |
| ---: | ---: | --- |
| 0 | 6 | Uppercase Maidenhead grid (space-padded; 4- or 6-character locator) |
| 6 | 1 | Capability bitmap: bit 0 Robust, bit 1 Normal, bit 2 Fast |
| 7 | 2 | Maximum CHAT fragment data size (normally 180 in Studio) |
| 9 | Remaining | UTF-8 station information (Studio encoder limits the input to 60 UTF-16 code units) |

A Beacon uses type HELLO, broadcast flag `02`, destination `*`, session/message ID zero, a single fragment and the station-information text `JungleLink beacon`. It includes the source identity and grid.

### PING / PONG

A PING is directed to one station, uses an empty payload and no ACK flag. It can be sent outside a session (session ID zero) or use the current session ID when addressing that connected peer. A responding Studio sends a PONG to the PING source, from the identity that was contacted, echoing the session ID. PONG does not request ACK and is not itself repeated.

Current PONG carries the same eight-byte layout as ACK, with the original PING message ID, zero bitmap, rounded receive SNR and suggested speed 255 (no suggestion). A legacy empty PONG still indicates a reply but has no remote report.

### ACK and PONG signal-report payload

| Payload offset | Bytes | Field |
| ---: | ---: | --- |
| 0 | 2 | Acknowledged message ID (PONG: PING message ID) |
| 2 | 4 | Received-fragment bitmap; bit i = fragment i; zero for PONG |
| 6 | 1 | Signed SNR estimate in dB; `80` hex = unknown (-128) |
| 7 | 1 | Suggested speed: 0, 1, 2 or 255 (no suggestion) |

The reported SNR describes the receiving station's modem estimate, not the RF signal strength in calibrated units. Local PONG receive SNR is a separate measurement. For ACK speed adaptation Studio's thresholds are 11 dB for Fast, 6 dB for Normal, below 6 dB for Robust (unknown: no suggestion).

BYE has an empty payload.

## Directed sessions and delivery

- CONNECT creates a nonzero session identifier. An enabled receiving station answers with CONNECT_ACK using that session and the contacted address. The Studio defaults to 3 total connect transmissions, selectable to 5; a failed connection stops rather than retrying forever.
- CHAT can be directed without a connection, or exchanged within a connected session. Studio's Request ACK checkbox is off by default; enabling it requests confirmation of all fragments. A connected session alone does not guarantee delivery.
- With ACK requested, the receiver sends a bitmap of received fragments. Selective-repeat ARQ resends missing fragments, with up to 8 retransmissions per fragment. The transport-neutral session supports a 1–4 fragment window; the radio Studio uses 1 (half-duplex stop-and-wait), allowing PTT release and an ACK between transmissions.
- The Studio starts retry timing after actual audio transmission completes; it coalesces delayed ACK responses. Without ACK, each fragment is sent once. A duplicate of a completed ACK-requested message can be ACKed again without displaying duplicate chat.
- RX reassembly is limited to 8 partial messages, with 180-second expiry; completed-message deduplication uses a 10-minute retention interval. BYE ends a session, and Stop ACK / Stop TX can cancel pending retransmissions.

## One-hop repeater

An RP broadcast is a new CHAT message from the repeater's own TX identity to `*`, session ID zero, with the original sender identified in the UTF-8 text:

```text
RP -- PD1TWO: Hallo Jungle!
```

It requests no acknowledgement and is not a transparent RF repeater. There is no hop-count or routing header, no control-frame relay and no multi-hop forwarding. The Studio declines messages already beginning with `RP --` (case-insensitive, permitting whitespace after RP), and suppresses duplicate source/text pairs. See [the server guide](SERVER.md#repeater) for timing and queue limits.

## Handheld single-frame broadcast profile

The bundled Python codec deliberately implements only this strict subset of version 1. It is also the handheld TX profile:

| Field | Handheld broadcast value |
| --- | --- |
| Type | CHAT (`14`) or CQ (`15`) |
| Flags / session | `02` / 0 |
| Message ID | CHAT 0–65535; CQ zero |
| Fragment index/count | `00 01` |
| Source | 2–10 ASCII uppercase letters, digits or slash |
| Destination | Length `01`, address `2A` (`*`) |
| Text | 1–64 printable ASCII bytes (0x20–0x7E) |
| Total length | 19 + S + P bytes |

The public [handheld tests](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/92741a02f190da98b237ee654ae37ad56b61ed20/crates/ferrite-core/tests/jl1.rs) include the portable compatibility vector. The JL1 Edition handheld RX parser also displays HELLO and CHAT/CQ from Studio, with truncation, non-ASCII substitution, and labels for directed/multi-part traffic. It does not negotiate sessions, reassemble long messages, send ACK/PONG or relay traffic automatically.

### Reference frame

CHAT from PD1TWO to all stations, ID 0x1234, payload `Hallo Jungle!`.

```text
4a 4c 14 02 00 00 12 34 00 01 06 50 44 31 54 57
4f 01 2a 00 0d 48 61 6c 6c 6f 20 4a 75 6e 67 6c
65 21 a8 c0 17 f0
```

Length: 38 bytes. CRC: `A8C017F0`. Run the [Python example](README.md#verify-a-packet-python) and tests to validate this frame.

### Control frame examples

These are illustrative serialized version-1 frames, including CRC, calculated from the documented field layout. They are outside the bundled Python codec's supported profile.

**PING:** PD1TWO → PA0TEST, session/message ID 0, empty payload, 31 bytes:

```text
4a 4c 18 00 00 00 00 00 00 01 06 50 44 31 54 57
4f 07 50 41 30 54 45 53 54 00 00 32 e2 86 fc
```

**PONG:** PA0TEST → PD1TWO, session/message ID 0, reference SNR +9 dB, 39 bytes:

```text
4a 4c 19 00 00 00 00 00 00 01 07 50 41 30 54 45
53 54 06 50 44 31 54 57 4f 00 08 00 00 00 00 00
00 09 ff 9f 72 33 19
```

**Beacon / HELLO:** PA0TEST → everyone, locator JO31AA, capabilities 7, maximum fragment 180, info `JungleLink beacon`, 52 bytes:

```text
4a 4c 11 02 00 00 00 00 00 01 07 50 41 30 54 45
53 54 01 2a 00 1a 4a 4f 33 31 41 41 07 00 b4 4a
75 6e 67 6c 65 4c 69 6e 6b 20 62 65 61 63 6f 6e
1b c5 7d 69
```

## Security, development and versioning

Radio packets are plaintext. CRCs and FEC provide error detection/correction, not encryption or source authentication; do not send credentials or secrets. BBS packet types are reserved for later integration; received text must not be executed as a command. An account-linked BBS would need a separate authentication mechanism. No BBS transport is currently specified.

The version nibble remains 1 for the present implementation. An incompatible wire or waveform change requires a new version and appropriate migration/compatibility vectors.

Implementation baseline: Studio feature-branch revision `76398f4352ffffcf885c86f13d18e89cd0fd6492`; public [handheld JL1 Edition baseline](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/92741a02f190da98b237ee654ae37ad56b61ed20/crates/ferrite-core/src/jl1.rs). This describes source behaviour; production deployment and real-radio results must be checked separately. No feature or Python code was changed by this documentation update.
