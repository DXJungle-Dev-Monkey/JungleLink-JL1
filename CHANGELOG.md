# Changelog

## Documentation update — 2026-12-26

- PROTOCOL.md: full **ENC payload-encryption specification** (flag `0x10`, ChaCha20-Poly1305, PBKDF2-HMAC-SHA256 salt `JL1 payload encryption v1` / 8,192 iterations, readable callsign/grid prefix, exact AAD and nonce rules, 120-byte core limit, `[encrypted]` placeholder with ACK intact, default off, legal warning, shared test vector — independently recomputed) replacing the old "packets are plaintext" claim, plus an implementation checklist for Studio/site.
- PROTOCOL.md: **relay/multihop header-relay specification** replacing the one-hop RP section (flags `0x20` RELAYED / `0x40` EXT_TRAILER / `0x80` reserved, TLV extension trailer with ORIGIN/LAST_RELAY/PATH/GATEWAY/SESSION_BINDING/ROLE, hop rules, dedupe key, repeater eligibility, legacy `RP --` parsing + migration path, byte-for-byte example frames with recomputed CRCs: plain, relayed, ENC+trailer).
- PROTOCOL.md: **BBS frames (JL5)** overview (kinds `0xB/0xC/0xD`, trailer-carried origin/gateway/session binding, Bluetooth raw-frame route), flags table completed, handheld profile updated to JL1 Chat Edition v1.0.14 (ENC, UTF-8/emoji), fictitious example identities throughout (reference/control frame CRCs recomputed; Python example/test vector updated to match).
- README.md / SERVER.md: ENC, relay migration, JL5 BBS, current versions (firmware v1.0.14, JL1 Chat v0.2.24 public) and DX Jungle credits kept prominent.
- Added CODEX-HANDOFF-ENC-RELAY.md: ready-to-use handoff for the site/Studio/BBS-server/repeater implementation.
- No wire-version or modem changes; header relay and ENC are additive flags/trailer within version 1.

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

