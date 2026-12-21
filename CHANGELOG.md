# Changelog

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
