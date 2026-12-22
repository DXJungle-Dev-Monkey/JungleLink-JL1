# Changelog

## Documentation update — 2026-12-22

- README rewritten as the public project home: DX Jungle / dxjungle.nl prominent in hero and credits, the three implementations (JungleLink Studio, Monkey Talkie JL1 Edition v1.0.9 live in the web flasher, JL1 Chat Android), handheld background-decoder behaviour, quick start, developer agreements, honest status and roadmap.
- PROTOCOL.md: full callsign-and-grid text convention specified (CQ/message formats, grid primary with optional GPS coordinates, opt-in default off, parsing rules, PSK Reporter / heard-beacon distance rationale, no wire change).
- Handheld profile brought current: background decoder on slot C, PTT menu with Quick Send 16 templates and favourite, auto-ACK for directed messages, full 256-character event-log text, JL1 frequency anywhere the radio transmits (18–64 incl. 11/10/6 m, 136–174, 200–260, 400–520 MHz), HF receive-only, Send location Off/Grid/Grid+GPS, P2000 FLEX default on fresh setups.
- Web flasher noted: catalogue Stable/JL1 Edition, local `.ffw` test-build picker, interrupted-update (layout 255) recovery.
- PSK Reporter reporting confirmed working: JungleLink Studio reports heard JL1 stations as mode JL1 using the callsign+grid convention; first confirmed spot 22 December 2026, monitor 19PD12 (JO31BG) on 27.250 MHz (11 m) hearing 19PD01, live on the PSK Reporter map. Handhelds do not report directly (no internet); the hearing Studio/gateway station reports.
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

