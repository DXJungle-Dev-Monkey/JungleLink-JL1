# History

JungleLink (JL1)
Created and originally developed in 2026 by PD1TWO (Dev-Monkey), founder of DX Jungle, the Netherlands.
https://dxjungle.nl

This page records the origin and public milestones of JungleLink
(JL1) so that the historical record stays public and verifiable as
the protocol grows and is developed further by others. Dates are
taken from this repository's [CHANGELOG.md](CHANGELOG.md) and the
public release records of the JL1 family; entries without a precise
public date are marked as approximate.

## Timeline

- **2026** — PD1TWO (Dev-Monkey), founder of DX Jungle in the
  Netherlands, creates JungleLink (JL1): an original digital radio
  messaging protocol with its own OFDM audio modem, designed to run
  over ordinary FM and SSB radio without using the internet as the
  message transport.
- **December 2026 (approx.)** — JungleLink Studio, the full browser
  station on [dxjungle.nl](https://dxjungle.nl), is developed as the
  first complete JL1 station (CAT/PTT radio control, directed chat,
  beacon, repeater, BBS gateway).
- **December 2026 (approx.)** — JL1 comes to handheld hardware: the
  Monkey Talkie 950 Pro JL1 Chat Edition firmware adds JL1 as a
  background decoder, hardware-tested on the real radio. The
  firmware builds on the third-party Ferrite base; the JL1 additions
  are DX Jungle developments, Ferrite remains its author's work.
- **21 December 2026** — This repository documents the public JL1
  overview, frame layout and implementation status
  (see CHANGELOG.md).
- **22 December 2026** — This repository becomes the public protocol
  home for other developers. PSK Reporter reporting for mode JL1 via
  JungleLink Studio is confirmed working, with the first confirmed
  spot on 27.250 MHz (11 m).
- **23 December 2026** — JL1 Chat for Android is published as a
  public, open-source client (GPL-3.0-or-later with backlink to
  dxjungle.nl), acoustic via phone speaker/microphone and as a
  Bluetooth companion to the Monkey Talkie.
- **26 December 2026** — The protocol specification is extended and
  published in full: station identity following the APRS SSID
  convention (`CALL-7` handheld), payload encryption (ENC),
  header-relay/multihop repeater frames, and the JL5 public offgrid
  BBS room. No wire-version change; JL1 remains wire version 1.
- **29 December 2026** — [libjl1](https://github.com/DXJungle-Dev-Monkey/libjl1)
  v0.1.0-alpha is published: the official standalone open-source C
  modem library for JL1, cross-validated with JungleLink Studio in
  both directions, so third parties can embed JL1 in their own
  software (WSJT-X-style programs, FLDigi, SDR++, GNU Radio,
  Raspberry Pi, embedded hardware).

## Origin statement

The official origin statement, to be preserved with the attribution
terms in [NOTICE](NOTICE):

> JungleLink (JL1)
> Created and originally developed in 2026 by PD1TWO (Dev-Monkey), founder of DX Jungle, the Netherlands.
> https://dxjungle.nl

JungleLink may grow worldwide and be developed further by anyone;
this record exists so that its origin — PD1TWO, Dev-Monkey and
DX Jungle — remains durable, public and verifiable. See
[AUTHORS.md](AUTHORS.md).
