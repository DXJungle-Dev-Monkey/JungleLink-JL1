# JungleLink JL1 — protocol specification

**JungleLink JL1 is developed by [DX Jungle](https://dxjungle.nl) (Dev-Monkey).** Its home is [dxjungle.nl](https://dxjungle.nl), where [JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html) runs; this document is the public wire specification for every implementation — web, Android and handheld firmware alike.

Wire version **1** (experimental) · Documentation updated 26 December 2026

This document describes the common JL1 frame, the extended Studio profile, the handheld profile and the text conventions every client follows. A compatible frame is one payload packet passed to the audio modem; relaying, payload encryption (ENC), BBS transport, sessions and acknowledgement policies run above that boundary. See [SERVER.md](SERVER.md) for operating behaviour.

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

#### Station identity and SSID (APRS convention adopted)

A JL1 station identity is:

```text
CALL[-SSID][@QUALIFIER]
```

`CALL` is the operator's callsign or Jungle ID. `-SSID` is the APRS
Secondary Station Identifier, adopted unchanged so one operator can run
several stations at once without duplicate callsigns: the home station
stays `PD1XYZ` while the handheld is `PD1XYZ-7`. SSID is a number
**0–15**. **SSID 0 is always written as the bare call** — `PD1XYZ`, never
`PD1XYZ-0`. The optional `@QUALIFIER` is the pre-existing suffix form
(account / Jungle ID / user qualifier, e.g. `PD1XYZ-7@19XX01`); the SSID
belongs to the station part and always comes before the `@`. The reserved
BBS service address `login@CALL[-SSID]` (e.g. `login@19XX01`,
`login@19XX01-10`) is a directed destination alias, not a station source;
there the SSID belongs to the station after the `@`.

The full identity — SSID included — is the station. `PD1XYZ` and
`PD1XYZ-7` are **different stations** everywhere a station is keyed:
frame `src`/`dst`, directed-chat threads, heard/stations lists, ACK
source, ENC prefix and AAD, BBS `src`/`dst`, and the extension-trailer
identities (ORIGIN / LAST_RELAY / PATH / GATEWAY). They may belong to the
same operator, and clients may group them by base call for display, but
must never merge them into one station entry or one chat thread — telling
the operator's stations apart is the whole point of the SSID.

**Validation (strict, canonical form).** Implementations must not send a
non-canonical identity, and must reject one as a station identity on
receipt (displaying the frame as activity is fine; never ACK, relay or
key a station entry on it):

- Wire identities are uppercase ASCII, no spaces. User input is trimmed
  and uppercased before validation; lowercase on the wire is invalid.
- `CALL`: 2–16 characters, `[A-Z0-9]+` segments separated by single
  slashes (`[A-Z0-9]+(/[A-Z0-9]+)*`) — no leading, trailing or doubled
  slash. (The handheld profile is tighter: the complete source identity
  including `-SSID` is at most 10 characters, see
  [Handheld profile](#handheld-profile).)
- Written SSID: `-` followed by `1`–`9` or `10`–`15`, i.e.
  `-(?:[1-9]|1[0-5])`. **No leading zeros** (`-07`, `-00` invalid), **no
  `-0`** (SSID 0 is the bare call), nothing above `-15`, no letters, no
  second hyphen. A settings value of SSID 0 serialises as the bare call.
- `@QUALIFIER`: `@` plus 1–20 characters from A–Z, 0–9, underscore, dot
  or hyphen, as before. The complete identity is at most 32 bytes.
- A group destination starts with `@` (`@JUNGLE`), and `*` addresses
  everyone. A source must be a station, not a group or wildcard.

Examples (fictitious): `PD1XYZ` (SSID 0, home), `PD1XYZ-7` (handheld),
`19XX01`, `19XX01-7`, `PD1XYZ-7@19XX01`, `login@19XX01`, `@JUNGLE`.

#### SSID meanings: APRS convention and JL1 assignments

JL1 adopts the APRS SSID recommendations (Bruninga's list; a convention,
not enforced by APRS itself). Only two assignments are JL1-normative
defaults: **SSID 0 = bare call for the primary/home station** and
**`-7` = handheld, the Monkey Talkie default** (JL1's own SSID
setting in the firmware, JL1 Tool menu item 7; the operator can
change it, 0–15, and 0 means the radio sends the bare call).
APRS-style numbering only: the JL1 SSID is fully separate from any
APRS decoder or APRS SSID setting on the same radio — changing one
never touches the other. The rest are recommendations:
JL1-specific assignments inside APRS's generic ranges are marked
*JL1 proposal* and must not be sold as APRS standard. An operator may use
any SSID 1–15 for any station; receivers must never infer capability,
role or permission from an SSID alone — HELLO capability bits and the
trailer ROLE bits are authoritative, the SSID is a human-readable hint.

| SSID | Written | APRS convention | JL1 use |
| ---: | --- | --- | --- |
| 0 | `CALL` (bare) | Primary station, usually fixed, message-capable | **Home station / main PC (Studio) — default** |
| 1 | `CALL-1` | Generic additional station / digipeater | *JL1 proposal:* secondary fixed / second PC station |
| 2 | `CALL-2` | Generic additional station / digipeater | *JL1 proposal:* repeater / relay station (digipeater analogue) |
| 3 | `CALL-3` | Generic additional station / digipeater | *JL1 proposal:* second repeater / additional infrastructure |
| 4 | `CALL-4` | Generic additional station / digipeater | *JL1 proposal:* additional fixed or experimental station |
| 5 | `CALL-5` | Other networks (D-STAR, phones, Android) | Phone/app-only station (e.g. JL1 Chat Audio mode with its own identity) |
| 6 | `CALL-6` | Special activity, satellite, camping, 6 m | Special / event / portable operation |
| 7 | `CALL-7` | Walkie-talkies, HTs, human-portable | **Handheld — Monkey Talkie default** |
| 8 | `CALL-8` | Boats, RVs, second main mobile | Second mobile station |
| 9 | `CALL-9` | Primary mobile, usually message-capable | Vehicle / primary mobile station |
| 10 | `CALL-10` | Internet, iGates, EchoLink, Winlink | *JL1 proposal:* internet / BBS gateway station (`login@CALL-10`) |
| 11 | `CALL-11` | Balloons, aircraft, spacecraft | Airborne station |
| 12 | `CALL-12` | APRStt, RFID, devices, one-way trackers | *JL1 proposal:* unattended node / beacon-only / tracker |
| 13 | `CALL-13` | Weather stations | Weather station |
| 14 | `CALL-14` | Truckers / full-time drivers | Full-time-driver mobile station |
| 15 | `CALL-15` | Generic additional station / digipeater | *JL1 proposal:* BBS server station when it needs its own radio identity distinct from the gateway; otherwise additional/experimental |

#### Addressing, alias matching and migration

- **Send to the full identity when you know it.** A directed message to
  `PD1XYZ-7` reaches that handheld; a directed message to bare `PD1XYZ`
  is an operator-level / legacy address (see alias rule), not a specific
  device. Heard lists and chat peers therefore always carry the full
  identity, so replies go to the station that actually transmitted.
- **Bare-call alias (back-compatibility):** a station with SSID ≠ 0
  recognises directed traffic addressed to its bare `CALL` as for-me, as
  well as traffic addressed to its exact `CALL-SSID`. So `PD1XYZ-7`
  accepts and ACKs a directed CHAT addressed to `PD1XYZ` — and the ACK
  (likewise PONG, CONNECT_ACK, BBS response) is sent **from the full
  identity `PD1XYZ-7`**, addressed to the original sender's full
  identity. The ACK source is how the sender learns which station
  answered. Traffic addressed to a *different* SSID of the same call
  (`PD1XYZ-9` heard by `PD1XYZ-7`) is directed to another station: display
  it as such, never ACK it.
- If the bare-call station and an SSID station are both on air, both may
  answer a bare-call message; duplicate ACKs from different full
  identities are harmless and idempotent — the sender accepts the first
  and shows which station(s) ACKed. Infrastructure acting purely as a
  repeater/gateway must not claim bare-call directed chat it is relaying
  (see [Relay](#relay--multihop-header-relay)).
- **Echo suppression is exact-identity only.** A frame whose `src` equals
  your own full identity is your echo; `PD1XYZ-7` heard by the `PD1XYZ`
  home station is another station (same operator, different radio) and is
  received, displayed and, if eligible, repeated normally. Conversely,
  deduplication and legacy-RP matching *may* recognise the same base call
  as the same operator (e.g. legacy `RP -- PD1XYZ: …` vs header-relayed
  `PD1XYZ-7` with the same text dedupe to one message, marked ↻), but
  that operator-level match is for dedupe/display only: it must not merge
  station entries or chat threads, and must not suppress an ACK.
- **Old clients keep working.** A client without SSID support is simply
  SSID 0: it sends and is addressed by the bare call, and an SSID station
  still answers it via the alias rule. A strict old parser may not accept
  a hyphenated `src` as a station identity; the message text (which also
  carries the full identity, below) stays readable, and broadcast traffic
  is unaffected. No wire-version change: the SSID travels inside the
  existing identity strings.
- Studio can additionally match its TX identity, profile callsign and
  Jungle ID (including the combined identity) when receiving directed
  traffic, under the same rules: exact full identity first, bare-call
  alias second, reply from the actual station identity. Matching is not
  authentication.

The SSID costs 2–3 bytes wherever the identity travels (header, text
prefix, trailer). Length budgets count it: handheld text stays ≤ 64 bytes
including the `CALL-7` prefix, ENC cores ≤ 120 bytes; drop location
before refusing, as specified below.

### Flags

| Mask | Meaning |
| --- | --- |
| `01` | ACK requested |
| `02` | Broadcast/group |
| `04` | Retransmission |
| `08` | More fragments follow |
| `10` | ENC — payload words encrypted (see [Payload encryption](#payload-encryption-jl1-enc)) |
| `20` | RELAYED — frame was relayed by a repeater/gateway (see [Relay](#relay--multihop-header-relay)) |
| `40` | EXT_TRAILER — payload ends with an extension trailer (see [Extension trailer](#extension-trailer)) |
| `80` | Reserved — must not be sent; receivers ignore it |

Broadcast and group messaging never request ACK. A sender must never set
the reserved `80` bit. Receivers must not reject a frame only because a
flag they do not implement is set; in particular an old client that does
not know `20`/`40` still displays the original message (see Relay).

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
| B | `1B` | BBS request (visitor → gateway, see [BBS frames](#bbs-frames-jl5)) |
| C | `1C` | BBS response (gateway → visitor) |
| D | `1D` | BBS transport ACK (fragment bitmap, like ACK) |

There is no separate Beacon or Repeater type. Beacon is a HELLO broadcast. Relaying is not a type either: a repeater re-sends the original CHAT/CQ frame with the RELAYED/EXT_TRAILER flags and an extension trailer (the legacy `RP --` text prefix is documented under [Legacy RP](#legacy-rp-text-prefix) for compatibility only). Other types are unassigned/reserved; implementations display activity from unknown/reserved frames without automatically executing or answering them.

## Payload formats

### CHAT and CQ

CHAT uses UTF-8 text (emoji and accented letters are ordinary text; length limits count bytes, not characters; control code points below U+0020, U+007F and U+0080–U+009F must not be sent). Studio allows up to 180 bytes per CHAT fragment, 4096 bytes per reassembled message and up to 24 fragments. The Studio composer has a 1000-character limit. CQ is UTF-8 broadcast text, without a session or required ACK. For the portable reference profile, use the smaller limits specified below.

### Callsign and grid inside the message text

CHAT and CQ text carries the sender's identity in the text itself: callsign first, grid square last. This is a convention on the payload text only, for every JL1 implementation (web Studio, Android clients, handheld firmware) to follow identically; it changes no frame, header or modem parameter, and the version nibble stays 1.

Formats (the identity token is the full station identity, SSID included
— a handheld writes `PD1XYZ-7`, its home station writes bare `PD1XYZ`):

- CQ: `CQ <IDENTITY> <GRID6>`, optionally followed by GPS coordinates:
  `CQ PD1XYZ-7 JO22NC`, or with coordinates
  `CQ PD1XYZ-7 JO22NC 52.0907N 5.1214E`.
- Ordinary messages (quick-send templates, free text): the identity
  leads, the grid square is the last token, GPS coordinates optionally
  after it: `PD1XYZ-7 QRV VOICE JO22NC`, or
  `PD1XYZ-7 QRV VOICE JO22NC 52.0907N 5.1214E`. A station with SSID 0
  writes the bare call: `PD1XYZ QRV VOICE JO22NC`.

`<GRID6>` is a 6-character Maidenhead locator in capitals, matching
`[A-R]{2}[0-9]{2}[A-X]{2}` (for example `JO22NC`). It comes from a GPS
fix or from a fixed position the operator entered; never from a
guessed or stale position presented as current. GPS coordinates are
decimal degrees with 4 decimals and the hemisphere letter attached,
latitude first: `<lat><N|S> <lon><E|W>`, no sign character (for
example `52.0907N 5.1214E`, `33.8688S 151.2093E`). Latitude is 0–90,
longitude 0–180.

Sending rules:

- Location is opt-in. The option defaults to off in every
  implementation: a grid or coordinates are sent only when the
  operator turned the option on. The grid is what is sent; GPS
  coordinates are a separate, more precise, optional extra on top of
  it (on the Monkey Talkie: MENU 0 4 7 7 "Send location" Off / Grid /
  Grid+GPS), never sent when only the grid was chosen.
- With the option on but no position known, send the message without
  a location. Never invent one, and never refuse or delay the message
  because the location is missing.
- If the location does not fit the fragment, send the text whole
  without it; never silently cut the operator's text to make room.
- ACKs never carry a location. HELLO/CONNECT keep carrying the grid
  in their binary payload as defined below; this convention is for
  CHAT/CQ text, which is what heard lists and logs actually store.

Parsing rules for receivers:

- Strip an optional trailing coordinate pair first (two tokens
  matching the `<lat><N|S> <lon><E|W>` shape above). The grid is then
  the last remaining token, if it matches `[A-R]{2}[0-9]{2}[A-X]{2}`.
  Senders use capitals; receivers should match case-insensitively and
  normalise to capitals.
- The identity is the first token, or the second token when the first
  is `CQ`. Parse it as `CALL[-SSID][@QUALIFIER]` under the strict rules
  in [Identities](#identities): `PD1XYZ-7` is station `PD1XYZ-7`, not
  callsign `PD1XYZ` with a suffix to strip. Heard lists, chat peers and
  stored logs keep the full identity.
- Everything between identity and grid is the message text. Unknown
  or extra tokens are ignored, and a message is never rejected,
  hidden or treated as invalid because the grid or coordinates are
  missing or do not parse — older clients send plain text, and that
  stays valid.
- Directed addressing stays in the frame header: source and
  destination identities there decide routing and ACKs. The text
  convention is supplementary. If header and text disagree, trust
  the header for addressing; the text identity is a claim, like every
  callsign heard on air, not authentication.

Why the identity travels in the text: reporting in the style of PSK
Reporter needs the callsign and grid of every station heard, and the
distance and bearing between heard beacons or stations need the grid
from both ends. Heard lists, event logs and exports store message
text; if callsign and grid only lived in a header or a system line,
they would be lost the moment a message is stored, forwarded or
exported. In the text they survive all of that, readable by old
clients and parseable by new ones. Display is separate from data: a
UI may suppress system information and show messages only, but the
callsign and grid stay in the message, available for parsing — heard
list, distance, reporting — whether or not the screen shows them.

This is no longer only a rationale: PSK Reporter reporting works.
JungleLink Studio reports heard JL1 stations to PSK Reporter as
mode JL1, taking callsign and grid from this convention, and the
spots appear live on the PSK Reporter map. Confirmed 22 December
2026 on 27.250 MHz (11 m), software DXJUNGLE.NL, listed as an
active JL1 monitor on 11 m. A handheld does not report directly — it has no internet
connection; the Studio or gateway station that hears it does the
reporting. Distance and bearing between heard beacons remain
planned.

PSK Reporter and SSID: the heard identity is always stored and shown in
full (`PD1XYZ-7`). Whether an external spot carries the SSID or the bare
operator callsign is the reporting client's documented choice (external
services differ in what their callsign field accepts); stripping the SSID
for the spot must never strip it from the local heard list, log or chat
peer. A relayed message is spotted as its **originator** with the
originator's grid, never as the repeater (see
[originator plotting](#originator-plotting-hard-client-rule)).

Compatibility: no wire change — same frames, same version nibble,
same modem; the SSID rides inside the existing identity strings. Old
clients display the text unchanged, grid and all;
new clients parse the extra identity out of it. A client that never
sends a location is fully interoperable; it simply does not appear
with a grid in other stations' heard lists. Implementations that
adopt this convention should use exactly these formats and the same
opt-in default, so a station heard by the web tool, an Android
client and a handheld yields the same callsign, grid, distance and
report everywhere.

### HELLO / CONNECT / CONNECT_ACK

| Payload offset | Bytes | Field |
| ---: | ---: | --- |
| 0 | 6 | Uppercase Maidenhead grid (space-padded; 4- or 6-character locator) |
| 6 | 1 | Capability bitmap: bit 0 Robust, bit 1 Normal, bit 2 Fast |
| 7 | 2 | Maximum CHAT fragment data size (normally 180 in Studio) |
| 9 | Remaining | UTF-8 station information (Studio encoder limits the input to 60 UTF-16 code units) |

A Beacon uses type HELLO, broadcast flag `02`, destination `*`, session/message ID zero, a single fragment and the station-information text `JungleLink beacon`. It includes the full source identity (SSID included) and grid — this is how a repeater/gateway station also exists as a station in its own right (see [originator plotting](#originator-plotting-hard-client-rule)).

### PING / PONG

A PING is directed to one station, uses an empty payload and no ACK flag. It can be sent outside a session (session ID zero) or use the current session ID when addressing that connected peer. A responding station sends a PONG to the PING source's full identity, **from its own full identity** — if the PING was addressed to the bare call and answered by `PD1XYZ-7` under the alias rule, the PONG source is `PD1XYZ-7`, so the sender sees which station answered — echoing the session ID. PONG does not request ACK and is not itself repeated (ACK relay, below, is the one control-frame relay exception; PING/PONG are never relayed).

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

ACK addressing: an ACK's `src` is the acknowledging station's full
identity (`PD1XYZ-7`, even when the acknowledged message was addressed
to bare `PD1XYZ` and accepted via the alias rule) and its `dst` is the
original sender's full identity. An ACK is originated only by the
station the message was addressed to (exact identity, or bare-call
alias); a repeater never originates an ACK for traffic it relays, but
may **relay** the endpoint's ACK back in multihop operation — see
[Directed relay and ACK relay](#directed-relay-and-ack-relay).

## Payload encryption (JL1 ENC)

Optional payload encryption, **off by default in every implementation**.
It exists so every JL1 implementation — web Studio, Android client,
handheld firmware — encrypts and decrypts identically. The Monkey Talkie
JL1 Chat Edition firmware and the JL1 Chat Android app already implement
exactly this section (hardware-verified 25 December 2026); Studio/site
implementations must match it byte for byte.

> **Legal warning.** Encrypted traffic is **not permitted on amateur,
> PMR or CB bands in many countries**. The operator is responsible for
> using encryption only where the rules for that band and service allow
> it. Station identification stays readable under this scheme (below),
> but that does not by itself make encrypted traffic lawful everywhere.
> Every implementation must show this warning where ENC is switched on.

### What is encrypted, what stays readable

Only the operator's **words** in a CHAT (kind 4) or CQ (kind 5) payload
are encrypted. Everything else stays readable:

- the frame header — source identity, destination identity, kind, flags,
  session, message id, fragment fields — so routing, ACKs and
  deduplication work exactly as for plain traffic;
- the identity/location prefix (below), so heard lists, distance and
  PSK Reporter reporting keep working for encrypted stations.

An encrypted frame sets flag `0x10`. The payload **core** layout is:

```text
[prefix_len u8][plain prefix][nonce 12][ciphertext][Poly1305 tag 16]
```

(An extension trailer may follow the tag; see
[Extension trailer](#extension-trailer). The trailer is stripped before
decryption and is never part of the ciphertext or the AAD.)

The plain prefix is the identity/location part, always ending in one
space, and is **never encrypted**:

- directed or broadcast CHAT: `<IDENTITY> `, or with Send location on
  `<IDENTITY> <GRID6> ` (GPS coordinates may follow the grid, as in the
  plain formats above);
- CQ: `CQ <IDENTITY> `, or `CQ <IDENTITY> <GRID6> `.

`<IDENTITY>` is the full station identity, SSID included: a handheld's
prefix is `PD1XYZ-7 ` or `PD1XYZ-7 JO22NC `, never the bare call. The
prefix identity must match the header `src` (receivers trust the header
for addressing; a mismatched prefix is a claim to display, not to route
by).

The encrypted plaintext is the operator's words only, UTF-8, emoji
allowed, no identity and no location inside. A bare CQ encrypts zero
words; a Quick Send template encrypts the template's words. Directed
frames keep flag `0x01` and are ACKed as usual — **including by a
receiver that cannot decrypt them**, because the header is readable.
ACK frames themselves are never encrypted. ENC applies to CHAT/CQ only;
never set `0x10` on HELLO/CONNECT/ACK/PING/PONG/BYE or BBS frames (the
public BBS room requires ENC off).

### Cryptography (exact)

- **AEAD:** ChaCha20-Poly1305 IETF as in RFC 8439 (12-byte nonce,
  16-byte tag, ChaCha block counter starting at 1 for the data).
- **Key derivation:** PBKDF2-HMAC-SHA256 over the passphrase's UTF-8
  bytes, salt exactly `JL1 payload encryption v1` (ASCII, no NUL),
  **8,192 iterations**, 32-byte output. Every implementation must use
  exactly these parameters: the same passphrase must derive the same key
  everywhere, and a different iteration count is a different key
  (traffic then reads as `[encrypted]`). A passphrase is 1–64 bytes of
  printable UTF-8 (the handheld keypad accepts 16 characters; a
  companion app may set up to 64 bytes over the link).
  Implementations store only the derived key, never the passphrase, and
  never display either.
  - Why 8,192: 50,000 iterations first tried in a test build blocked the
    handheld's UI/link task for seconds in software SHA-256 and, at its
    24 MHz rest clock, past its watchdog — setting a key timed the
    companion app out and reset the radio. The radio also derives in
    slices between UI passes so the link answers at once and the
    watchdog is fed throughout (see checklist). Passphrase length is the
    real defence either way; use a long passphrase.
- **Additional authenticated data (AAD), exactly:**

```text
"JL1ENC1" || src || 0x00 || dst || 0x00 || msg_id (u16 BE) || kind (u8)
```

  where `src` and `dst` are the header identities as bytes, **full
  identity including any `-SSID`** (`*` for broadcast), and `msg_id` is
  the wire message id (0 for CQ). Changing the SSID therefore changes
  the AAD: the same words under the same key and nonce encrypt
  differently from `PD1XYZ` and from `PD1XYZ-7`, and a receiver must
  build the AAD from the header bytes exactly as received, never from a
  stripped base call. The plain prefix is **not** in the AAD; it is a
  readable claim, like the identity in plain text. Flags, session and
  fragment fields are not in the AAD either — which is why a repeater
  can add RELAYED/EXT_TRAILER without breaking decryption.

### Nonce rules (exact)

A nonce must **never repeat under the same key**. Each implementation
must guarantee this by its own means: a persisted per-send counter, or a
random 96-bit nonce from a real RNG.

The handheld keeps a persisted counter in its settings; its nonce is
`counter (u32 BE) || msg_id (u16 BE) || FNV-1a(src) (u32 BE) ||
now_ms low 16 bits (BE)`, and the counter block is reserved in settings
and saved **before** the frame transmits, so a power cut cannot make it
repeat after reboot. The counter is never reset, not even when the key
is cleared and the same passphrase set again. Copying one station's
settings (derived key and counter together) onto a second radio
weakens this; set the passphrase afresh on each radio instead. The same
applies to browser/app storage: never clone a derived key + nonce state
to a second station.

### Size limits

- Plain handheld-profile payloads: at most **64 bytes including the
  identity/grid prefix** (bytes, so an emoji counts four; the `-7`
  costs 2 of them).
- An **encrypted payload core is at most 120 bytes** in one fragment.
  Fixed overhead is 29 bytes: 1 prefix-length byte, 12 nonce, 16 tag.
  The words therefore fit in `120 - 29 - prefix_len` bytes: with prefix
  `PD1XYZ JO22NC ` (14 bytes) up to 77 bytes of words, with `PD1XYZ `
  (7 bytes) up to 84; a handheld prefix `PD1XYZ-7 JO22NC ` (16 bytes)
  leaves 75, `PD1XYZ-7 ` (9 bytes) leaves 82.
- If the words do not fit with the location, the location is dropped
  first, as with plain text; if they still do not fit, the message is
  refused whole with a clear reason — never cut, and **never sent plain
  instead** when ENC is on.
- Encrypted frames are single-fragment. A receiver treats a
  multi-fragment or over-120-byte encrypted core as undecryptable
  (placeholder below) rather than failing. (An extension trailer after
  the tag does not count toward the 120-byte core limit, but the whole
  frame must still fit the 512-byte modem packet.)

### Receiving

- Flag `0x10`, a key set, authentication succeeds: display and log the
  plain prefix followed by the decrypted words (a bare CQ shows the
  prefix alone, trimmed).
- No key, wrong key, authentication failure, or a malformed payload:
  display and log the readable prefix identity with the placeholder
  `[encrypted]` — for example `PD1XYZ-7 JO22NC [encrypted]`, directed
  `PD1XYZ-7 > 19XX01: PD1XYZ-7 [encrypted]`. Never show ciphertext or
  gibberish, and never crash on a malformed prefix (validate
  `prefix_len` against the actual payload length first).
- A directed encrypted frame is ACKed exactly like a plain one, key or
  no key. Retransmissions are ACKed again and shown once.
- Deduplication is unchanged, except that the encrypted payload bytes
  take part in the duplicate check, so two different encrypted messages
  under one id are not mistaken for one.
- Plain traffic is received exactly as before, key set or not. A set key
  decrypts received traffic whether or not encryption is switched on for
  sending; the on/off switch governs sending only. ENC defaults to off
  for sending in every implementation.

### Security notes, honestly

Everyone who knows the passphrase can read and forge messages; the
readable identity is a claim, not authentication, and there is no
per-station key, no forward secrecy and no replay protection beyond the
ordinary deduplication window. A derived key stored in settings (radio
flash, browser/app storage, a settings backup) can be recovered by
anyone with raw access to that storage, though never the passphrase.
PBKDF2 slows offline guessing, it does not stop it.

### Shared test vector

Every implementation must reproduce this vector exactly before it ships
ENC (passphrase, key, AAD, ciphertext and tag):

- Passphrase: `jungle-test-key`
- Derived key (PBKDF2-HMAC-SHA256, salt `JL1 payload encryption v1`,
  8,192 iterations):
  `5979f6dfb2db63c9f47a2d15c5b8dd669516990201678037c993a4138650fac5`
- Nonce: `000102030405060708090a0b`
- src `PD1XYZ`, dst `19XX01`, msg_id `0x1234`, kind 4 (CHAT), so the
  AAD is `4a4c31454e433150443158595a0031395858303100123404`
  (this vector deliberately uses the bare call = SSID 0 and is
  unchanged by the SSID convention; only the src string changes with an
  SSID, and the AAD changes with it — from `PD1XYZ-7` to `19XX01` the
  AAD would be `4a4c31454e433150443158595a2d370031395858303100123404`,
  with prefix `PD1XYZ-7 JO22NC `, and ciphertext/tag would differ)
- Plain prefix: `PD1XYZ JO22NC ` (14 bytes)
- Plaintext words: `héllo 🐒` (UTF-8 `68c3a96c6c6f20f09f9092`)
- Ciphertext: `f40f14fdf2fee69275b3c8`
- Tag: `18552bfdcf1b03d07d0ab449b1807a20`

So the full payload core is
`0e 50443158595a204a4f32324e4320 000102030405060708090a0b
f40f14fdf2fee69275b3c8 18552bfdcf1b03d07d0ab449b1807a20`
(0x0e = 14 prefix bytes). The RFC 8439 AEAD and Poly1305 vectors must
also pass in an implementation's test suite. (This vector was
recomputed independently for this document — PBKDF2 key, AAD bytes,
ciphertext and tag all match.)

### ENC implementation checklist (Studio / site / new clients)

1. Derive the key with the exact PBKDF2 parameters above; add the test
   vector as a unit test first and make it pass before wiring any UI.
2. Store only the derived key; never store, log or display the
   passphrase or the key. ENC send-switch defaults to **off**; show the
   legal warning (amateur/PMR/CB, many countries) at the switch.
3. Compose the readable prefix exactly as plain text (full identity
   including `-SSID`, optional grid/GPS, trailing space) and encrypt
   **only the words** — never encrypt the prefix, never put
   identity/location inside the plaintext.
4. Build the AAD exactly as specified (header identities as received,
   SSID included, `0x00` separators, msg_id u16 BE, kind u8). Do not add
   flags/session/prefix, and never strip an SSID before building it.
5. Guarantee nonce uniqueness under the key (persisted counter reserved
   before TX, or real-RNG 96-bit nonce). Never reset the counter when
   the key is cleared/re-set; never clone key+counter to another station.
6. Enforce the 120-byte core limit; drop location before refusing; if it
   still does not fit, refuse whole — never truncate, never fall back
   to plain while ENC is on.
7. On RX: strip any extension trailer first, validate `prefix_len`,
   decrypt, and on any failure show prefix + `[encrypted]`. ACK directed
   frames regardless of decryptability.
8. Embedded/constrained targets: run PBKDF2 **sliced** between UI/link
   passes (or in a background task) so a watchdog is fed and the link
   stays responsive; a blocking derivation reset the handheld in
   testing. Measure derivation time at the lowest clock, not just full
   speed.
9. Interop-test against the handheld/app with the shared test vector
   plus one live directed and one broadcast message each way, including
   wrong-key placeholder and ACK-without-key, before announcing ENC.
   Include an SSID station (`CALL-7`) in the interop test: prefix, AAD
   and ACK source must all carry the full identity.


## Directed sessions and delivery

- CONNECT creates a nonzero session identifier. An enabled receiving station answers with CONNECT_ACK using that session, from its own full identity (SSID included) to the requester's full identity — including when the CONNECT was addressed to the bare call and accepted via the alias rule. The Studio defaults to 3 total connect transmissions, selectable to 5; a failed connection stops rather than retrying forever.
- CHAT can be directed without a connection, or exchanged within a connected session. Directed threads are keyed by the peer's full identity: `PD1XYZ` and `PD1XYZ-7` are separate threads even for one operator. A reply goes to the sender's full identity; only a first contact with no heard identity uses the bare call (alias address). Studio's Request ACK checkbox is off by default; enabling it requests confirmation of all fragments. A connected session alone does not guarantee delivery.
- With ACK requested, the receiver sends a bitmap of received fragments, from its full identity to the sender's full identity. The sender matches an ACK by acknowledged message id and bitmap; an ACK from `PD1XYZ-7` for a message addressed to bare `PD1XYZ` completes delivery and identifies the answering station. Selective-repeat ARQ resends missing fragments, with up to 8 retransmissions per fragment. The transport-neutral session supports a 1–4 fragment window; the radio Studio uses 1 (half-duplex stop-and-wait), allowing PTT release and an ACK between transmissions.
- The Studio starts retry timing after actual audio transmission completes; it coalesces delayed ACK responses. Without ACK, each fragment is sent once. A duplicate of a completed ACK-requested message can be ACKed again without displaying duplicate chat.
- RX reassembly is limited to 8 partial messages, with 180-second expiry; completed-message deduplication uses a 10-minute retention interval. BYE ends a session, and Stop ACK / Stop TX can cancel pending retransmissions.

## Relay / multihop (header relay)

A repeater (or gateway) relays a frame by **re-sending the original
frame**, not by composing a new message. This replaces the legacy
one-hop `RP --` text prefix (kept parseable below) and is the format
the site/Studio repeater must migrate to.

### What a repeater changes — and what it must not change

The repeater keeps these **byte-for-byte unchanged**:

- `src` (= the originator), `dst`, kind, session, `msg_id`,
  fragment index/count;
- the payload **core** (everything before the extension trailer).

It only:

- sets flags `0x20` (RELAYED) and `0x40` (EXT_TRAILER), keeping the
  other flags as received (broadcast stays broadcast, directed stays
  directed to the same `dst`; it never adds or removes an ACK request —
  an ACK request on a directed frame still belongs to the endpoint, see
  [Directed relay and ACK relay](#directed-relay-and-ack-relay));
- appends/updates the extension trailer at the **end** of the payload;
- recomputes payload length and the frame CRC-32.

Because the core and header identities are unchanged, three things hold
by construction: an ENC frame's AAD stays valid (flags/trailer are not
in the AAD), deduplication sees the same message, and **old clients
that know nothing about relaying still display the original text**
(they may show trailer bytes as trailing garbage after the text — new
clients strip the trailer; see parser rules). The repeater's own
identity travels in the trailer (LAST_RELAY/PATH), never in `src`.
All trailer identities are full identities, SSID included: ORIGIN is the
originator exactly as in `src` (`PD1XYZ-7`), LAST_RELAY/PATH carry each
repeater's full identity (e.g. `19XX01-2`), GATEWAY the gateway's full
identity or its `login@CALL[-SSID]` service address.

### Extension trailer

```text
payload = [core][ext_body][ext_len u8][0x4A 'J'][0x58 'X']
ext_body = [version u8 = 1][hop_count u8][hop_limit u8][TLV ...]
TLV = [type u8][len u8][value len bytes]
```

`ext_len` is the **total trailer length including the ext_len byte and
the two magic bytes**, i.e. `len(ext_body) + 3`. A parser that sees
flag `0x40` reads the last two payload bytes; only if they are `4A 58`
('JX') and `ext_len` points inside the payload does it treat the tail
as a trailer. `core` is then `payload[0 .. payload_len - ext_len]`.

TLV types (version 1):

| Type | Name | Value |
| ---: | --- | --- |
| 1 | ORIGIN | Originator identity, full form incl. `-SSID` (ASCII, exactly as in `src` for relayed CHAT/CQ/ACK) |
| 2 | LAST_RELAY | Full identity (incl. `-SSID`) of the station that relayed this copy |
| 3 | PATH | Relay full identities in order, each `[len u8][identity]`; at most 4 entries (drop oldest beyond 4, keep LAST_RELAY accurate) |
| 4 | ORIGIN_MSG | Original msg_id, u16 BE (legacy/interop aid) |
| 5 | GATEWAY | Gateway full identity (incl. `-SSID`) or `login@CALL[-SSID]` service address (BBS/internet gateway that injected or will receive the frame) |
| 6 | SESSION_BINDING | Opaque session-binding bytes — **never a secret, token or password** |
| 7 | RX_SNR | Signed SNR estimate at the relay, i8 dB (`-128` = unknown) |
| 8 | FREQ_HZ | Frequency the relay heard/sent on, u32 BE Hz |
| 9 | TIMESTAMP | Unix time at the relay, u32 BE seconds |
| 10 | ROLE | Role bits: bit 0 repeater, bit 1 gateway, bit 2 BBS, bit 3 internet-bridge |

Rules:

- **Unknown TLV types are skipped** (using their length), never an
  error. A TLV whose length runs past `ext_body` makes the trailer
  invalid (below).
- Parser validation: flag `0x40` set **and** magic `JX` **and**
  `ext_len` within the payload **and** `version == 1` **and** TLVs fit
  exactly inside `ext_body`. If any check fails, the trailer is
  ignored: treat the whole payload as the core (ordinary payload /
  ENC placeholder rules apply) and **never crash**. A frame with `0x40`
  clear is never trailer-parsed, even if it happens to end in `JX`.
- RELAYED (`0x20`) without a valid trailer still means "relayed, path
  unknown"; display may mark it relayed (↻) without inventing a path.
- **ENC:** the trailer sits **after** ciphertext+tag. Strip it before
  decryption; it is not in the AAD and not encrypted. The 120-byte ENC
  limit applies to the core, not core+trailer.
- Keep trailers small: identities and PATH are the expensive part
  (each `-SSID` adds 2–3 bytes per identity). A relay must refuse (not
  truncate the core) if core+trailer would exceed the modem packet or
  its fragment limit.
- Trailer identities must pass the strict identity validation in
  [Identities](#identities); a trailer carrying a non-canonical identity
  (`-0`, `-07`, `-16`, lowercase) is invalid and ignored as a trailer
  (the core still displays). For relayed CHAT/CQ/ACK, ORIGIN must equal
  `src`; if it does not, trust `src` for plotting and treat ORIGIN as
  corrupt metadata. (BBS gateway frames are the exception: ORIGIN is
  the visitor while `src` may be the gateway — see
  [BBS frames](#bbs-frames-jl5).)

### Hop rules

- The originator sends with `hop_count = 0` and normally **no trailer
  at all** (no RELAYED/EXT_TRAILER flags).
- A repeater relaying a frame with no trailer treats it as
  `hop_count = 0`, `hop_limit = 3` (default start), and emits
  `hop_count = 1`, `hop_limit = 2`.
- Each further relay increments `hop_count` by 1 and decrements
  `hop_limit` by 1. **Drop the frame when `hop_limit` would reach 0**
  (i.e. never relay a frame received with `hop_limit <= 1` after
  decrementing to 0 — the copy you heard is the last hop). With the
  default start of 3 a message travels at most 3 relay hops.
- Update LAST_RELAY to your own full identity, append yourself to PATH
  (cap 4), keep ORIGIN as the originator, and refresh RX_SNR /
  FREQ_HZ / TIMESTAMP / ROLE if you send them.
- **Deduplication key:** `src + dst + kind + msg_id + frag_idx +
  hash(core)`, with `src`/`dst` as full identities. The trailer is
  deliberately not in the key, so the same message arriving via
  different relays (or direct + relayed) dedupes to one display, and a
  repeater never relays its own relayed copy again. Keep a dedupe cache
  with expiry (10 minutes matches existing completed-message dedupe;
  bound the cache size, e.g. 200 entries). A secondary operator-level
  match (same base call, same dst/kind/msg_id/core, or legacy-RP origin
  vs header origin) may additionally coalesce display of the same
  message heard under `CALL` and `CALL-7` — display only, never station
  merging (see [Identities](#identities)).
- **Delay + jitter:** wait a randomised delay before relaying
  (operator-configured base delay plus jitter) and defer while the
  channel/TX queue is busy. If during the wait you hear the same
  dedupe key already relayed (RELAYED flag, same core), cancel your
  relay — **the first repeater wins**, receivers dedupe the rest.
- Display: show the original text once; a repeat/relay of an own or
  already-shown message is marked with a repeated symbol (↻) on the
  existing message rather than a second bubble, with hop/path detail
  available (e.g. `↻ via 19XX01-2, hop 1`) where the UI supports it.
  Who the message is plotted as is the hard rule below.

### Originator plotting (hard client rule)

A repeated/relayed message is plotted as its **originator**, never as
the repeater. This is a hard rule for every client (app, Studio/site,
firmware heard list), for header relay and legacy RP alike:

- The station plotted — Stations/heard entry, chat peer/thread, station
  chip, map position, distance/bearing and PSK Reporter spot — is the
  originator: header-relay `src` (= trailer ORIGIN, e.g. `PD1XYZ-7`),
  or the legacy `RP -- ORIGIN:` identity. A message from `PD1XYZ-7`
  repeated by `19XX01` is a `PD1XYZ-7` message, full stop.
- The repeater (legacy frame `src`, trailer LAST_RELAY/PATH) appears
  **only** in relay details: the ↻ marker, `↻ via 19XX01, hop 1`, path
  display. A relayed copy must not create or update a chat thread,
  station chip, heard entry or PSK Reporter spot for the repeater, and
  must not update the repeater's last-heard time, grid or SNR.
- **Exception:** a repeater that also transmits as a station in its own
  right — its own HELLO beacon, CQ or chat from its own full identity —
  is plotted as that station, with its own grid, on the strength of
  *those* transmissions. Relaying alone never makes it a heard station.
- Heard/SNR honesty: a relayed copy updates the **originator's**
  last-heard time, marked *via repeater*. The SNR measured on the
  repeater→receiver path is path SNR: label it as via-repeater and never
  overwrite the originator's direct-path SNR with it. Distance/bearing
  use the originator's grid; if the originator's grid is unknown, show
  no distance — never substitute the repeater's grid. A PSK Reporter
  spot is the originator with the originator's grid; without an
  originator grid there is no spot.
- Directed relay keeps `dst`: a message to `PD1XYZ-7` via a repeater is
  a directed chat with the originator as peer, for-me recognition
  includes the bare-call alias (`PD1XYZ` addressed, `PD1XYZ-7` answers),
  and replies/ACKs are addressed to the originator's full identity,
  never to the repeater.

### Directed relay and ACK relay

Directed CHAT relay and the return ACK relay are part of this
specification (multihop phase; a client/firmware may ship broadcast
relay first and mark directed/ACK relay as its next phase, but must not
invent a different format):

- A repeater may relay **directed CHAT** (kind 4, `dst` = one station,
  SSID included) exactly like broadcast: original frame unchanged,
  `dst` preserved (never rewritten to `*`, never to the repeater),
  RELAYED/EXT_TRAILER + trailer appended, hop/dedupe/delay rules as
  above. ENC directed frames relay without the key (trailer after the
  tag, AAD untouched).
- The endpoint ACKs the **originator** (ACK `src` = endpoint full
  identity, `dst` = originator full identity). A repeater may then
  **relay that ACK** (kind 6) back with the same extension trailer:
  ORIGIN = ACK sender (= ACK `src`), LAST_RELAY/PATH = repeater(s),
  hop_count/hop_limit, dedupe and delay+jitter exactly as for CHAT.
  This refines the older shorthand "never repeat ACK": **no repeater
  ever originates a fresh ACK** for traffic it relays, and an ACK is
  relayed only as the return leg of a directed exchange — when the
  repeater relayed (or heard relayed) the directed CHAT it answers
  (reversed src/dst, acknowledged msg_id in the ACK payload), or when
  the ACK already carries a valid relay trailer with hop_limit left.
  A repeater ACKs in its own name only when the message was addressed
  to the repeater itself as endpoint (exact identity; a repeater acting
  in the relay role does not claim bare-call alias traffic it is
  relaying — the endpoint station answers that).
- Worked flow: `19XX01` → `PD1XYZ-7` directed CHAT (ACK requested);
  repeater `19XX01-2` relays it unchanged + trailer (LAST_RELAY
  `19XX01-2`); `PD1XYZ-7` plots peer `19XX01`, ACKs from `PD1XYZ-7` to
  `19XX01`; `19XX01-2` relays the ACK + trailer; `19XX01` marks the
  message delivered, ACKed by `PD1XYZ-7` via `19XX01-2`. At no point
  does `19XX01-2` become the chat peer, the ACK source, or a heard
  station on the strength of the relaying.

### Repeater eligibility and behaviour

- Relay **eligible broadcast CHAT/CQ** (`dst` = `*` or a group,
  broadcast flag set) and, in the multihop phase above, **directed
  CHAT plus its return ACK**. A BBS gateway handling directed BBS
  frames is a different role, see [BBS frames](#bbs-frames-jl5).
- **Never relay** PING, PONG, BYE, CONNECT, CONNECT_ACK, HELLO or
  BBS kinds (`0xB/0xC/0xD`) as a repeater, never originate an ACK for
  relayed traffic, and never relay a frame whose `src` is your own
  full identity (local echo / your own TX). Same base call, different
  SSID (`PD1XYZ-7` heard by `PD1XYZ`) is *not* your echo — relay it if
  eligible.
- Relayed broadcast copies request no ACK; a directed frame's ACK
  request is preserved for the endpoint. Queue relay TX **behind operator TX**
  (operator traffic always wins), bound the queue, expire stale queued
  relays instead of sending them late in a batch, and rate-limit relay
  TX so a busy channel is not flooded.
- Repeating is **default off** and an explicit operator choice, like
  every automatic TX in JL1. Stop TX disarms it.
- Honest limits: half-duplex radio, one decoder audio route on the
  handheld, no carrier-sense guarantee, no route discovery. Two
  repeaters can still both relay before hearing each other; dedupe at
  receivers is what makes that harmless. This is store-and-forward
  repeating, not a mesh routing protocol and not an analogue repeater.

### Legacy RP (text prefix)

The old Studio repeater composed a **new** broadcast CHAT from the
repeater's own identity, session 0, with the originator in the text:

```text
RP -- PD1XYZ-7: Hallo Jungle!
```

Variants seen in the wild (all must stay parseable): `RP -- ORIGIN:
text`, `RP--ORIGIN: text`, case-insensitive `rp --`, optional
whitespace after `RP`, and a repeated-symbol display form. ORIGIN is a
full identity, SSID included (`RP -- PD1XYZ-7: …`); the parser must
accept and preserve the `-SSID`, and operator-level dedupe may match a
legacy bare origin against the same operator's `CALL-7` header-relayed
copy. Receivers parse legacy RP for deduplication and ↻ display:
extract ORIGIN and the inner text, dedupe against the same
originator+text heard direct or header-relayed, and show it once marked
relayed — plotted as the ORIGIN, with the legacy frame `src` (the
repeater) only in the ↻ via detail, per the
[originator-plotting rule](#originator-plotting-hard-client-rule).
Legacy RP lost the original `dst` (directed chat became broadcast
text); header relay preserves it, which is part of why TX migrates. A
repeater must never re-relay a legacy-RP message (that was the old
one-hop rule and stays).

**Migration path for the site/Studio repeater (Codex):**

1. **Dual-read first:** ship a receiver that parses header relay
   (flags/trailer) *and* legacy RP, deduping both against direct
   traffic with the keys above. No TX change yet.
2. **Switch TX to header relay:** relay by re-sending the original
   frame + trailer as specified (full identities incl. SSID in
   ORIGIN/LAST_RELAY/PATH); stop composing `RP --` text and stop
   putting the repeater identity in `src`. Keep eligibility, delay,
   queue and default-off behaviour. Directed CHAT + ACK relay follow
   the multihop rules above when that phase ships; client plotting is
   originator-first from day one, legacy RP included.
3. **Dual-read period:** keep legacy-RP parsing while old Studio
   repeaters are still on air. Legacy TX may be removed as soon as
   step 2 ships; legacy *parsing* stays until no RP-prefixed traffic
   has been seen for a full release cycle — and harmlessly forever,
   since it is only a text parse.
4. Verify with the example frames below (byte-for-byte, CRC included)
   and with one live test: originator → repeater → listener shows the
   text once, plotted as the originator and marked ↻ via the repeater
   (no heard entry for the repeater from the relay alone), and a second
   repeater hearing both copies relays neither again.

### Example frames (byte-for-byte)

All examples use fictitious identities: `PD1XYZ` / `PD1XYZ-7`
(originator, bare = SSID 0 and handheld), `19XX01` (home station /
repeater) and `19XX01-2` (repeater station), msg_id `0x1234`, session 0.
CRC-32 is over all preceding frame bytes, serialized big-endian; every
CRC below was recomputed for this document and can be verified from the
hex as printed.

**1. Ordinary broadcast CHAT** — flags `02`, payload core
`PD1XYZ Hallo Jungle! JO22NC` (27 bytes), frame 52 bytes,
CRC `559C5260`:

```text
4a 4c 14 02 00 00 12 34 00 01 06 50 44 31 58 59
5a 01 2a 00 1b 50 44 31 58 59 5a 20 48 61 6c 6c
6f 20 4a 75 6e 67 6c 65 21 20 4a 4f 32 32 4e 43
55 9c 52 60
```

**2. The same frame relayed once by `19XX01`** — `src`/`dst`/kind/
msg_id/core unchanged, flags `62` (`02|20|40`), trailer
`01 01 02` (version 1, hop_count 1, hop_limit 2) + TLVs ORIGIN
`PD1XYZ`, LAST_RELAY `19XX01`, PATH [`19XX01`], ROLE `01` (repeater),
then `22 4a 58` (ext_len 0x22 = 34, magic `JX`). Payload 61 bytes
(27 core + 34 trailer), frame 86 bytes, CRC `20659523`:

```text
4a 4c 14 62 00 00 12 34 00 01 06 50 44 31 58 59
5a 01 2a 00 3d 50 44 31 58 59 5a 20 48 61 6c 6c
6f 20 4a 75 6e 67 6c 65 21 20 4a 4f 32 32 4e 43
01 01 02 01 06 50 44 31 58 59 5a 02 06 31 39 58
58 30 31 03 07 06 31 39 58 58 30 31 0a 01 01 22
4a 58 20 65 95 23
```

**3. ENC + trailer layout** — the [test-vector](#shared-test-vector)
encrypted core (54 bytes: prefix_len `0e`, prefix `PD1XYZ JO22NC `,
nonce, ciphertext, tag) with a trailer appended **after the tag**:
`01 01 02` + ORIGIN `PD1XYZ`, LAST_RELAY `19XX01`, ROLE `01`, then
`19 4a 58` (ext_len 0x19 = 25). Flags `70` (`10|20|40`), payload
79 bytes (54 core + 25 trailer), frame 109 bytes, CRC `B021A151`.
Strip the 25 trailer bytes and the remaining core decrypts with the
test-vector key/AAD exactly as specified. (A directed ENC frame like
this is relay-eligible under the directed-relay rules above; the
repeater needs no key.)

```text
4a 4c 14 70 00 00 12 34 00 01 06 50 44 31 58 59
5a 06 31 39 58 58 30 31 00 4f 0e 50 44 31 58 59
5a 20 4a 4f 32 32 4e 43 20 00 01 02 03 04 05 06
07 08 09 0a 0b f4 0f 14 fd f2 fe e6 92 75 b3 c8
18 55 2b fd cf 1b 03 d0 7d 0a b4 49 b1 80 7a 20
01 01 02 01 06 50 44 31 58 59 5a 02 06 31 39 58
58 30 31 0a 01 01 19 4a 58 b0 21 a1 51
```

**4. Handheld broadcast CHAT with SSID** — `src` `PD1XYZ-7`, flags
`02`, payload core `PD1XYZ-7 Hallo Jungle! JO22NC` (29 bytes; identity
in header and text prefix alike), frame 56 bytes, CRC `278A4B26`:

```text
4a 4c 14 02 00 00 12 34 00 01 08 50 44 31 58 59
5a 2d 37 01 2a 00 1d 50 44 31 58 59 5a 2d 37 20
48 61 6c 6c 6f 20 4a 75 6e 67 6c 65 21 20 4a 4f
32 32 4e 43 27 8a 4b 26
```

**5. The same frame relayed once by `19XX01-2`** — flags `62`,
trailer `01 01 02` + ORIGIN `PD1XYZ-7`, LAST_RELAY `19XX01-2`, PATH
[`19XX01-2`], ROLE `01`, then `28 4a 58` (ext_len 0x28 = 40). Payload
69 bytes (29 core + 40 trailer), frame 96 bytes, CRC `C32B2BD8`.
Clients plot `PD1XYZ-7`; `19XX01-2` appears only as ↻ via:

```text
4a 4c 14 62 00 00 12 34 00 01 08 50 44 31 58 59
5a 2d 37 01 2a 00 45 50 44 31 58 59 5a 2d 37 20
48 61 6c 6c 6f 20 4a 75 6e 67 6c 65 21 20 4a 4f
32 32 4e 43 01 01 02 01 08 50 44 31 58 59 5a 2d
37 02 08 31 39 58 58 30 31 2d 32 03 09 08 31 39
58 58 30 31 2d 32 0a 01 01 28 4a 58 c3 2b 2b d8
```

**6. Directed CHAT relayed** — `PD1XYZ-7` → `19XX01`, ACK requested,
flags `61` (`01|20|40`), core `PD1XYZ-7 Hallo thuis! JO22NC`
(28 bytes), trailer as in example 5 (40 bytes). `dst` is preserved;
payload 68 bytes, frame 100 bytes, CRC `D59B7543`:

```text
4a 4c 14 61 00 00 12 34 00 01 08 50 44 31 58 59
5a 2d 37 06 31 39 58 58 30 31 00 44 50 44 31 58
59 5a 2d 37 20 48 61 6c 6c 6f 20 74 68 75 69 73
21 20 4a 4f 32 32 4e 43 01 01 02 01 08 50 44 31
58 59 5a 2d 37 02 08 31 39 58 58 30 31 2d 32 03
09 08 31 39 58 58 30 31 2d 32 0a 01 01 28 4a 58
d5 9b 75 43
```

**7. The endpoint's ACK, relayed back** — ACK `19XX01` → `PD1XYZ-7`
(kind `16`, flags `60`, header msg_id 0, payload acknowledges
`0x1234`, bitmap bit 0, SNR unknown `80`, speed `ff`), trailer
`01 01 02` + ORIGIN `19XX01` (the ACK sender), LAST_RELAY
`19XX01-2`, PATH [`19XX01-2`], ROLE `01`, then `26 4a 58`
(ext_len 0x26 = 38). Payload 46 bytes (8 core + 38 trailer), frame
78 bytes, CRC `9BD424B7`. The repeater relayed this ACK; it did not
originate it:

```text
4a 4c 16 60 00 00 00 00 00 01 06 31 39 58 58 30
31 08 50 44 31 58 59 5a 2d 37 00 2e 12 34 01 00
00 00 80 ff 01 01 02 01 06 31 39 58 58 30 31 02
08 31 39 58 58 30 31 2d 32 03 09 08 31 39 58 58
30 31 2d 32 0a 01 01 26 4a 58 9b d4 24 b7
```

## BBS frames (JL5)

BBS-over-radio (JL5) is a **public room at a gateway station**, purely
over the ether and offgrid: anyone with JL1 who hears the station can
connect to its gateway (e.g. `login@PD1XYZ-1`), see whose station it
is, read the room and leave a message behind — **no internet, no
grant, no login, no pairing**. A visitor's client talks JL1 to the
gateway's radio; the gateway (JungleLink Studio at the home station,
opt-in) stores the room locally and answers. Everything on this link
is public and **ENC must be off**; commands, replies and left-behind
messages travel readable by anyone in range, and there is no private
mail in the public room.

**Identity is a claim, not proof.** The visitor identity is whatever
the frame header says (`PD1XYZ-7`); nothing in JL5 public mode
authenticates it, and anyone can transmit any callsign. The room
therefore shows authors as claimed identities, and the gateway
protects itself with rate limits and owner moderation (below), not
with login. An authenticated user session / pairing key is a possible
**later** extension — the capability name `auth1` is reserved for it —
and is explicitly **not** required, specified or built now; a gateway
must never demand it for the public room.

The older flow — a one-use grant fetched over HTTPS per operation —
is **legacy/optional only**: a client may offer it when the user
explicitly chooses it while online, but it is never required before
transmitting to the public room and never a silent fallback when the
public connect fails.

Identities on this link are full identities, SSID included: a visitor
handheld is `PD1XYZ-7` in `0xB` `src`, `0xC` `dst`, `0xD` src/dst and
trailer ORIGIN; the gateway is its full identity or `login@CALL[-SSID]`
service address in `dst`/`src` and trailer GATEWAY. **Never strip the
SSID:** replies and transport ACKs go to the visitor's exact identity
(`PD1XYZ-7`, never the bare `PD1XYZ`), and `PD1XYZ`, `PD1XYZ-7` and
`PD1XYZ-1` are different stations in heard lists, sessions, rate
limits and stored-message authorship.

| Kind | Direction | Meaning |
| --- | --- | --- |
| `0xB` BBS request | visitor → gateway | Directed, fragmented (window 1); gateway accepts fragments up to 180 bytes, handheld/Bluetooth paths fragment at 64 |
| `0xC` BBS response | gateway → visitor | Directed, fragmented reply |
| `0xD` BBS transport ACK | either | Fragment bitmap ACK for `0xB`/`0xC`, same 8-byte layout as ACK |

Future-proofing headers (so a later Android/handheld gateway needs no
text tricks):

- BBS frames may carry the same **extension trailer** as relayed chat:
  ORIGIN (the visitor's full identity, e.g. `PD1XYZ-7`), GATEWAY (the
  gateway's full identity or `login@CALL[-SSID]` service address, e.g.
  `login@19XX01` / `login@19XX01-10`), SESSION_BINDING (opaque,
  non-secret binding bytes only — never any secret),
  ROLE (bit 1 gateway / bit 2 BBS / bit 3 internet-bridge), plus
  LAST_RELAY/PATH/RX_SNR/FREQ_HZ/TIMESTAMP when a frame was relayed.
  Flags `0x20|0x40` then mean exactly what they mean for CHAT.
- The Bluetooth companion route passes BBS frames as **raw JL1 frames
  including any trailer** (firmware extension: binary JL1 sub-op 5 for
  TX kinds `0xB`/`0xD`, EVENT kind 9 pushes for received `0xC`/`0xD`,
  advertised by HELLO caps bit 16; the radio builds `src` from its own
  full identity (`CALL-7` by default), ACKs directed `0xC` itself with
  `0xD` from that identity, and must refuse
  while ENC is on). Identity stays in the radio; the app never invents
  a source identity. Firmware without the extension is never sent these
  bytes — the app says a firmware update is needed, or to use Audio
  mode, and sends nothing.
- A plain repeater never relays BBS kinds; only a station acting as
  BBS gateway (ROLE bit 1/2) originates, answers or forwards them, and
  then only within its gateway session rules.

### JL5 public room protocol (`public1`)

The payload of `0xB`/`0xC` is one UTF-8 JSON object (`v:2` is the BBS
payload version, not the JL1 wire version). Unknown JSON fields are
ignored by both sides; unknown capability strings in `caps` are
ignored, never an error. Frames are directed: visitor `0xB` goes to
`login@CALL[-SSID]` (or the gateway's full identity), gateway `0xC`
answers from that same address to the visitor's **exact** identity
incl. SSID, and `0xD` transport ACKs follow the same exact
identities. The gateway station is visible like any station: it
announces itself with its normal HELLO/beacon under its own full
identity, visitors plot it as the originator of its own
welcome/response frames, and the visitor is plotted from their own
CONNECT `src` — originator rules apply unchanged, nobody is plotted
for relaying or answering on someone else's behalf.

**Connect.** No credentials, no pairing, nothing fetched online
first:

```json
{"v":2,"op":"connect","id":"PD1XYZ-7","gw":"PD1XYZ-1","caps":["public1"]}
```

`id` is the visitor's claimed full identity and must match the frame
`src`; `gw` is the gateway's full identity (the station behind the
`login@PD1XYZ-1` service address). The gateway answers on `0xC`:

```json
{"v":2,"op":"welcome","sid":"89abcdef01234567","gw":"PD1XYZ-1","station":"PD1XYZ home station","text":"Welcome to the PD1XYZ public room. LIST, READ <id>, POST <text>, MORE, BYE. Max post 240 chars.","more":false}
```

`sid` is 8 random bytes as 16 lowercase hex characters. It is only a
session handle so commands and replies can be matched on a shared
channel — **not authentication**: it travels in clear, anyone who
hears it can use it, and the gateway must not treat possession of a
`sid` as proof of identity. `station` is the human-readable station /
owner name the visitor sees; `text` is the room banner incl. the
house rules and limits; `more:true` means the banner continues via
`MORE`. A welcome may carry `"caps":["public1"]` to advertise what
the gateway speaks. If the same visitor retransmits CONNECT while
their session is still alive (lost welcome), the gateway re-sends the
welcome with the **same** `sid` instead of opening a second session.
If the gateway cannot take another visitor it answers
`{"v":2,"op":"error","code":"busy","text":"..."}` and the client
retries later — it does not fall back to any online flow.

**Commands.** One command per `0xB`, `ctr` starting at 1 and strictly
increasing per session:

```json
{"v":2,"op":"cmd","sid":"89abcdef01234567","ctr":1,"cmd":"LIST"}
{"v":2,"op":"cmd","sid":"89abcdef01234567","ctr":2,"cmd":"READ 12"}
{"v":2,"op":"cmd","sid":"89abcdef01234567","ctr":3,"cmd":"POST Hello from the hill, nice station!"}
{"v":2,"op":"cmd","sid":"89abcdef01234567","ctr":4,"cmd":"MORE"}
{"v":2,"op":"cmd","sid":"89abcdef01234567","ctr":5,"cmd":"BYE"}
```

- `LIST` — newest left-behind messages first: id, claimed author
  identity, and a snippet (age/time only if the gateway clock is
  trustworthy; offgrid it may show sequence only).
- `READ <id>` — full text of one message, with its claimed author.
- `POST <text>` — leave a public message in the room. Stored
  persistently by the gateway with a monotonically increasing id and
  the claimed author identity; it survives gateway restarts and is
  readable by later visitors. There is no subject/private-mail form:
  everything posted is public.
- `MORE` — next page of the previous `LIST`/`READ`/banner when its
  response had `"more":true`; with nothing pending it answers
  `more:false` and a short "(no more)" text.
- `BYE` — end the session; the gateway answers a final `resp` and
  then forgets the `sid`. A client may also just stop transmitting;
  the idle timeout cleans up.

**Responses** echo the command counter:

```json
{"v":2,"op":"resp","sid":"89abcdef01234567","ctr":1,"more":true,"text":"12 PD1ABC-7: Hello from the hill...\n11 19XX02: CQ test, anyone copy?"}
{"v":2,"op":"resp","sid":"89abcdef01234567","ctr":3,"more":false,"text":"Posted as #13. Thanks!"}
{"v":2,"op":"error","code":"rate_limited","text":"Please wait a minute between posts."}
```

Error codes: `rate_limited`, `too_long` (post over the gateway's
length limit), `unknown_session` (bad/expired `sid`, or frame `src`
not matching the session's claimed identity — the client reconnects
with a fresh CONNECT), `busy`. Gateways may add codes (e.g.
`bad_command`, `not_found` for a missing `READ` id); clients display
`text` and treat unknown codes generically, never crash. An error
response to a command carries the same `sid`/`ctr` when known.

**Retransmission / idempotence.** Radio loses frames, so: an exact
retransmission (same `sid`, same `ctr`, same `cmd`) gets the cached
response re-sent and the command is **not executed again** — a
retried `POST` must never post twice. A `ctr` at or below the last
processed one with a *different* command is rejected (error, no
execution). The client accepts a `resp` only for its current `sid`
and the `ctr` it is waiting on; anything else is ignored. Sessions
expire after **10 minutes idle** (operator-tunable); an expired
session answers `unknown_session` and the client simply reconnects —
reconnecting is free and needs no credentials.

**Anti-spam and moderation (gateway, mandatory).** A public room
with claimed identities survives on limits, not login. Operator
tunable, with these defaults: post length max **240 characters**
(`too_long` beyond it, limit announced in the welcome banner); post
cooldown **60 s per claimed identity** and a daily post cap per
identity (`rate_limited`); duplicate-text suppression; a bounded
room (e.g. newest 200 messages kept, oldest pruned); connect/command
rate limiting per identity; and owner moderation — delete any
message, clear the room, block a claimed identity (knowing a block is
only as strong as the claim: a spoofer can change callsign, so limits
per identity plus a global post rate cap are the real defence). No
private mail, no attachments, no executable content: message text is
displayed, never executed. The gateway operator can switch the
public room off entirely; a switched-off room simply does not answer
CONNECT (or answers `busy`).

**Later, reserved — not now.** Authenticated user sessions /
pairing keys may be added as a future capability: the name `auth1`
is reserved in `caps` for that, alongside today's `public1`. That is
the whole reservation — no wire format, crypto or requirement is
defined here, `public1` clients and gateways must keep working
without it, and unknown caps are ignored so the extension can land
without breaking the public room.

### Connectionless public BBS (public default since 1 January 2027)

The same public room is also reachable **connectionless**, and that
is the public default: the visitor sends one normal directed JL1
text message to the gateway identity (full `CALL-SSID` or its
bare-call alias; app entry convention `login@CALL-SSID`) whose
words start with `BBS` (case-insensitive, bare `BBS` = HELP), and
the gateway answers with one to three short directed text messages.
No CONNECT, no WELCOME transfer, no session, no per-fragment BBS
ACKs; presentation (welcome screen, menus, formatting, caching)
lives in the client. The connected `public1` mode above remains
the optional reliable-transfer mode. Both modes share one room:
posts, persistence, anti-spam and moderation are common, and a post
from either mode is visible in both. ENC off, identity claim-only,
answers to the sender's exact identity incl. SSID — never strip
the SSID. No firmware or wire-protocol change: commands and answers
are ordinary directed JL1 text messages.

| Command | Answer |
|---|---|
| `BBS HELP` | `BBS HELP LIST READ <id> POST <txt> USERS INFO NEXT PREV` |
| `BBS LIST` | Page 1, newest first, max 5: `#<id> <call>: <text>` lines, plus `BBS page <p>/<t> NEXT/PREV` only when more pages exist; empty room: `BBS empty - POST <txt>` |
| `BBS NEXT` / `BBS PREV` | Next/previous LIST page, paging state per sender |
| `BBS READ <id>` | `BBS #<id> <call>: <full text>` |
| `BBS POST <text>` | `BBS posted #<id>` |
| `BBS USERS` | `BBS users: <recently active calls>` (connectionless + connected) |
| `BBS INFO` | `BBS <station> posts=<n> users=<n> connectionless` |
| anything else | `BBS error <reason>` |

Every answer message starts with `BBS ` except LIST post lines
(`#<id> <call>: <text>`); each stays within the normal JL1 text
limit and a command gets at most ~3 answer messages (READ of a
long connected-mode post may take more, to keep the full text).
Retries are deduped — same sender + message-ID (any command) and
same sender + identical POST text within the dedupe window
(reference 120 s) re-send the cached answer without re-executing,
so a retried POST never posts twice; identical-text dedupe is
POST-only, since repeated LIST/NEXT/PREV is refresh/paging.
Answers go through the TX queue with listen-before-talk plus a
turnaround delay; BBS commands and answers are never repeated and
a gateway never answers its own messages. Reference implementation:
JL1 Repeater connectionless mode + JL1 Chat connectionless default
(1 January 2027); server work order for the home station:
[CODEX-HANDOFF-BBS-CONNECTIONLESS.md](CODEX-HANDOFF-BBS-CONNECTIONLESS.md).

## Handheld profile

The Monkey Talkie 950 Pro JL1 Chat Edition (v1.0.14, the only choice
in the DX Jungle
[web flasher](https://dxjungle-dev-monkey.github.io/Monkey-Talkie-950-Pro/))
runs JL1 as a background decoder on slot
C — 434.750 MHz FM by default, speaker muted, raw audio to the
decoder, like the P2000 pager it shares the slot with — while the
radio keeps working as a normal handheld. P2000 FLEX is the default
decoder on fresh setups. The JL1 frequency can be set anywhere the
radio can transmit (18–64 MHz including 11 m, 10 m and 6 m, 136–174,
200–260 and 400–520 MHz; 29.600 MHz 10 m preset), and a receive-only
HF mode decodes JL1 across the full HF range in SSB/AM, like SSTV
reception; no ACK is sent from HF, as the handheld has no SSB
transmitter.

Handheld behaviour on the wire:

- **Identity:** the handheld station is `CALL-7` by default — SSID 7
  (handheld) from JL1's own SSID setting in the firmware (JL1 Tool
  menu item 7, APRS-style numbering, fully separate from the APRS
  decoder/SSID), operator-changeable 0–15, where 0 sends the bare call. The full identity is used
  everywhere: frame `src`, text/ENC prefix, ACK source, heard/chat
  identity in the companion app. This is what stops the handheld and
  the home station colliding as duplicate callsigns.
- TX is broadcast CHAT/CQ in the strict single-frame profile below,
  from the PTT menu: free text, CQ, and Quick Send (16 templates with
  the full identity prepended, persistent favourite on PTT). With Send
  location on, the grid (and optionally GPS coordinates) is appended
  per the text convention above.
- Directed CHAT addressed to the handheld's exact identity
  (`CALL-7`) **or to its bare call** (`CALL`, alias rule) is
  **auto-ACKed from `CALL-7`** with the standard ACK payload (session
  copied, cumulative fragment bitmap, SNR unknown `80`, suggested speed
  255), including while the background decoder runs. Broadcasts and
  messages to other stations — including another SSID of the same
  call — are never ACKed; a retransmission flag is ACKed again so
  Studio ARQ keeps working. ACKs are queued behind operator TX, never
  sent over voice TX, and dropped rather than retried if they cannot
  go out promptly.
- RX shows every message, including directed traffic to other
  stations as `SRC > DST: text` (full identities), with full text up
  to 256 characters in the event log. Long Studio messages appear per
  fragment, labelled, without reassembly. Relayed/legacy-RP messages
  plot the originator in heard/event views, repeater only as ↻ via
  (see [originator plotting](#originator-plotting-hard-client-rule)).
- ENC (MENU 0 4 7 8 on/off, default off; key MENU 0 4 7 9, clear 0 4 7 0) exactly as specified above, UTF-8/emoji text, heard-stations list, and CW decode/Fox hunt/Message card alongside JL1.
- No sessions, CONNECT, PING/PONG or repeater relay on the handheld (a firmware repeater function is a possible later addition, directed/ACK relay included as a later phase; the header-relay spec above is written so it can adopt it without a wire change);
  those remain Studio behaviours. There is no TX busy lockout:
  transmitting is always the operator's decision.

The bundled Python codec deliberately implements only the strict
single-frame broadcast subset of version 1 — the handheld TX
profile:

| Field | Handheld broadcast value |
| --- | --- |
| Type | CHAT (`14`) or CQ (`15`) |
| Flags / session | `02` / 0 |
| Message ID | CHAT 0–65535; CQ zero |
| Fragment index/count | `00 01` |
| Source | Full identity `CALL[-SSID]`, 2–10 ASCII characters total incl. `-SSID` (strict rules in [Identities](#identities); default `CALL-7`) |
| Destination | Length `01`, address `2A` (`*`) |
| Text | 1–64 UTF-8 bytes including identity/grid prefix (plain); ENC core ≤ 120 bytes |
| Total length | 19 + S + P bytes |

The handheld RX parser also displays HELLO and CHAT/CQ from Studio, with labels for directed/multi-part traffic; valid UTF-8 (emoji included) is kept exactly in logs, and a display without the glyph shows one `?` per missing character.

### Reference frame

CHAT from PD1XYZ (fictitious; bare call = SSID 0 — this reference
vector is unchanged by the SSID convention) to all stations, ID
0x1234, payload `Hallo Jungle!`. The same handheld with SSID 7 sends
`src` `PD1XYZ-7` instead; see example frame 4 above for that layout
with the text-convention prefix.

```text
4a 4c 14 02 00 00 12 34 00 01 06 50 44 31 58 59
5a 01 2a 00 0d 48 61 6c 6c 6f 20 4a 75 6e 67 6c
65 21 25 d2 01 72
```

Length: 38 bytes. CRC: `25D20172`. Run the [Python example](README.md#verify-a-packet-python) and tests to validate this frame.

### Control frame examples

These are illustrative serialized version-1 frames, including CRC, calculated from the documented field layout. They are outside the bundled Python codec's supported profile.

**PING:** PD1XYZ-7 → 19XX01, session/message ID 0, empty payload, 32 bytes, CRC `A9FBE24C`:

```text
4a 4c 18 00 00 00 00 00 00 01 08 50 44 31 58 59
5a 2d 37 06 31 39 58 58 30 31 00 00 a9 fb e2 4c
```

**PONG:** 19XX01 → PD1XYZ-7, session/message ID 0, reference SNR +9 dB, 40 bytes, CRC `04701000`:

```text
4a 4c 19 00 00 00 00 00 00 01 06 31 39 58 58 30
31 08 50 44 31 58 59 5a 2d 37 00 08 00 00 00 00
00 00 09 ff 04 70 10 00
```

**Beacon / HELLO:** 19XX01 → everyone, locator JO31AA, capabilities 7, maximum fragment 180, info `JungleLink beacon`, 51 bytes:

```text
4a 4c 11 02 00 00 00 00 00 01 06 31 39 58 58 30
31 01 2a 00 1a 4a 4f 33 31 41 41 07 00 b4 4a 75
6e 67 6c 65 4c 69 6e 6b 20 62 65 61 63 6f 6e 69
c2 13 cd
```

**ACK (bare-call alias):** a directed CHAT addressed to bare `PD1XYZ`
is answered by the handheld from its full identity — ACK PD1XYZ-7 →
19XX01, acknowledging msg_id `0x1234`, bitmap bit 0, SNR unknown,
40 bytes, CRC `AD9473E1`:

```text
4a 4c 16 00 00 00 00 00 00 01 08 50 44 31 58 59
5a 2d 37 06 31 39 58 58 30 31 00 08 12 34 01 00
00 00 80 ff ad 94 73 e1
```

## Security, development and versioning

Radio packets are plaintext **unless** the optional ENC payload encryption above is switched on (default off; only the message words are encrypted, header and identity/grid prefix stay readable, and encrypted traffic may not be permitted on amateur/PMR/CB bands in many countries). CRCs and FEC provide error detection/correction, not source authentication; identity is a claim, not proof. Do not send credentials or secrets — in particular never a BBS password on air (the JL5 public room needs no login at all, see [BBS frames](#bbs-frames-jl5)). Received text must not be executed as a command.

The version nibble remains 1 for the present implementation. An incompatible wire or waveform change requires a new version and appropriate migration/compatibility vectors.

Implementation baseline (26 December 2026): Monkey Talkie JL1 Chat Edition v1.0.14 in the web flasher and JL1 Chat Android v0.2.24 implement ENC, UTF-8/emoji and the JL5 BBS client (Audio mode; Bluetooth BBS frames need the firmware extension specified above) — ENC send/receive hardware-verified. The SSID station-identity convention (`CALL-7` handheld default, bare-call alias, originator plotting) is specified here as the JL1 standard and is being implemented in the next firmware/app builds; the published v1.0.14/v0.2.24 builds predate it and use the bare call (SSID 0), which stays fully interoperable. Header relay/multihop, directed relay and ACK relay in this document are the specification for the Studio/site repeater migration and any future firmware repeater; the legacy `RP --` repeater is what current Studio builds still transmit, so dual-read is required during migration. This describes source behaviour; production deployment and real-radio results must be checked separately.

---

*JungleLink JL1 © 2026 [DX Jungle](https://dxjungle.nl) (Dev-Monkey). Try it at [dxjungle.nl](https://dxjungle.nl) — [JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html) is the reference station.*

