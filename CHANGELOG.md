# Changelog

## v0.1.0 — 2027-01-02

First regular release of the JungleLink (JL1) protocol
specification and Python reference codec: a tested, citable
snapshot of JL1 wire version 1 as running today in JungleLink
Studio, Monkey Talkie 950 Pro firmware, JL1 Chat for Android
and libjl1. The specification remains marked experimental;
this release does not freeze the protocol. Wire compatibility
with existing JL1 stations is unchanged. Citation and archive
metadata added (CITATION.cff, .zenodo.json, version 0.1.0).
Tests: 14 Python unit tests passing
(`python3 -m unittest test_jl1 test_jl5_public`).


## Documentation update — 2026-12-26

- PROTOCOL.md: **JL5 is a public offgrid BBS room (`public1`)** — connect/list/read/post/more/bye over `0xB/0xC/0xD` JSON, purely over the ether: **no internet, HTTPS grant, login or pairing required** (grant flow demoted to legacy/optional, never a silent fallback), identity claim-only (`CALL-7` exact, never stripped), persistent left-behind messages, anti-spam/moderation defaults, retransmission idempotence, `auth1` reserved as a later authenticated-session extension. This supersedes the grant-matching requirement noted below. CODEX-HANDOFF-ENC-RELAY.md gained a "FIRST for Codex" work order with exact flow, migration from the grant flow and acceptance criteria; README.md/SERVER.md made consistent; `test_jl5_public.py` validates the spec's JSON examples.
- PROTOCOL.md: full **ENC payload-encryption specification** (flag `0x10`, ChaCha20-Poly1305, PBKDF2-HMAC-SHA256 salt `JL1 payload encryption v1` / 8,192 iterations, readable callsign/grid prefix, exact AAD and nonce rules, 120-byte core limit, `[encrypted]` placeholder with ACK intact, default off, legal warning, shared test vector — independently recomputed) replacing the old "packets are plaintext" claim, plus an implementation checklist for Studio/site.
- PROTOCOL.md: **relay/multihop header-relay specification** replacing the one-hop RP section (flags `0x20` RELAYED / `0x40` EXT_TRAILER / `0x80` reserved, TLV extension trailer with ORIGIN/LAST_RELAY/PATH/GATEWAY/SESSION_BINDING/ROLE, hop rules, dedupe key, repeater eligibility, legacy `RP --` parsing + migration path, byte-for-byte example frames with recomputed CRCs: plain, relayed, ENC+trailer).
- PROTOCOL.md: **BBS frames (JL5)** overview (kinds `0xB/0xC/0xD`, trailer-carried origin/gateway/session binding, Bluetooth raw-frame route), flags table completed, handheld profile updated to JL1 Chat Edition v1.0.14 (ENC, UTF-8/emoji), fictitious example identities throughout (reference/control frame CRCs recomputed; Python example/test vector updated to match).
- README.md / SERVER.md: ENC, relay migration, JL5 BBS, current versions (firmware v1.0.14, JL1 Chat v0.2.24 public) and DX Jungle credits kept prominent.
- Added CODEX-HANDOFF-ENC-RELAY.md: ready-to-use handoff for the site/Studio/BBS-server/repeater implementation.
- PROTOCOL.md: **station identity / APRS SSID convention** as JL1 standard — `CALL[-SSID][@QUALIFIER]`, SSID 0–15 with 0 written as the bare call, `-7` handheld (Monkey Talkie default from its APRS SSID setting), strict canonical validation (no `-0`, no leading zeros, nothing above `-15`), SSID table separating APRS meanings from JL1 proposals (`-2` repeater, `-10` internet/BBS gateway, `-15` BBS server, `-1` secondary PC, `-5` phone/app, `-9` mobile), full identity everywhere (header src/dst, text/ENC prefix, ENC AAD, ACK source, BBS `0xB/0xC/0xD`, trailer ORIGIN/LAST_RELAY/PATH/GATEWAY), bare-call alias answering from `CALL-7`, separate stations/threads per SSID, exact-identity echo suppression, old bare-call clients unaffected. ENC test vector and reference frame unchanged (bare call = SSID 0); SSID AAD variant documented.
- PROTOCOL.md: **originator plotting (hard client rule)** — relayed/legacy-RP messages plot the originator (`PD1XYZ-7`) in heard/chat/map/distance/PSK spot, repeater (`19XX01`) only in ↻ via detail, no heard entry/thread/spot for a repeater from relaying alone (own HELLO/CQ/chat makes it a station in its own right), via-marked last-heard and path-SNR honesty. **Directed relay + ACK relay** specified (dst preserved, endpoint ACK relayed back with ext-trailer/dedupe/hop-limit/delay, repeater never originates an ACK) as the multihop phase. New byte-for-byte example frames with recomputed CRCs: SSID broadcast `278A4B26`, SSID relayed `C32B2BD8`, directed relay `D59B7543`, ACK relay `9BD424B7`; PING/PONG/ACK control examples updated to `PD1XYZ-7`.
- README.md / SERVER.md / hardware guide: SSID identity, originator plotting, directed/ACK relay migration notes; CODEX-HANDOFF-ENC-RELAY.md gained §0 (SSID acceptance, alias, plotting, PSK choice) and BBS grant-matching requirement for `CALL-7` (match registered call or register explicitly, else handheld BBS login breaks).
- Python reference codec: strict SSID source validation (`CALL-7` accepted; `-0`/`-07`/`-16` rejected) with tests; reference vector unchanged.
- No wire-version or modem changes; header relay and ENC are additive flags/trailer within version 1, and the SSID rides inside existing identity strings.

## Documentation update — 2026-12-22

- README rewritten as the public project home: DX Jungle / dxjungle.nl prominent in hero and credits, the three implementations (JungleLink Studio, Monkey Talkie JL1 Edition v1.0.9 live in the web flasher, JL1 Chat Android), handheld background-decoder behaviour, quick start, developer agreements, honest status and roadmap.
- PROTOCOL.md: full callsign-and-grid text convention specified (CQ/message formats, grid primary with optional GPS coordinates, opt-in default off, parsing rules, PSK Reporter / heard-beacon distance rationale, no wire change).
- Handheld profile brought current: background decoder on slot C, PTT menu with Quick Send 16 templates and favourite, auto-ACK for directed messages, full 256-character event-log text, JL1 frequency anywhere the radio transmits (18–64 incl. 11/10/6 m, 136–174, 200–260, 400–520 MHz), HF receive-only, Send location Off/Grid/Grid+GPS, P2000 FLEX default on fresh setups.
- Web flasher noted: catalogue Stable/JL1 Edition, local `.ffw` test-build picker, interrupted-update (layout 255) recovery.
- PSK Reporter reporting confirmed working: JungleLink Studio reports heard JL1 stations as mode JL1 using the callsign+grid convention; first confirmed spot 22 December 2026, on 27.250 MHz (11 m), live on the PSK Reporter map. Handhelds do not report directly (no internet); the hearing Studio/gateway station reports.
- BBS gateway remains a documented concept, not implemented; beacons and heard-beacon distance/bearing planned.
- No wire-version, modem or Python code changes.

## Unreleased

- Documented the JL1 single-frame CHAT and CQ broadcast layout.
- Added a Python packet codec and a 38-byte handheld compatibility vector.
- Added tests for bit errors, truncated frames and inconsistent headers with valid CRCs.
- Recorded IC-7300 and FT-991A receive settings from field tests.

### Documentation update — 2026-12-21

- Expanded the public overview with a Studio/handheld capability matrix, current implementation status and radio use cases.
- Documented the general v1 frame layout, modem overview, HELLO/Beacon, PING/PONG signal reports, directed chat, Connect, ACK and one-hop CHAT repeater behaviour.
- Added a separate operator/server guide with defaults, delays, deduplication, rate limits, safety/operating constraints and distinct-identity troubleshooting.
- Added illustrative HELLO, PING and PONG packet examples with CRCs; retained the 38-byte handheld reference vector.
- Recorded the handheld JL1 Edition menus and current FT-991A Studio mode-switch behaviour, distinguishing source/simulated tests from physical-radio verification.
- No firmware, modem, Python code, existing tests, license or wire-version changes.

