# Codex handoff — JL1 SSID identity + ENC + header relay + BBS headers

**JungleLink JL1 is developed by [DX Jungle](https://dxjungle.nl)
(Dev-Monkey); credits to DXJungle.nl.** This file is the ready-to-use
handoff for the site / JungleLink Studio / BBS-server / site-repeater
implementation. The normative specification is
[PROTOCOL.md](PROTOCOL.md) (26 December 2026); this file says what
already exists, what to build, and in which order. Fictitious example
identities throughout: `PD1XYZ`, `PD1XYZ-7`, `19XX01`, `19XX01-2`.

## What firmware/app already do (do not reinvent)

- **Monkey Talkie JL1 Chat Edition v1.0.14** (web flasher, only
  choice): ENC send/receive hardware-verified (key set via Android
  into the radio, radio encrypts standalone, ENC on/off MENU 0 4 7 8,
  key 0 4 7 9, clear 0 4 7 0, default off), UTF-8/emoji, Quick Send,
  auto-ACK for directed chat, heard stations, CW/Fox hunt/Message
  card, P2000 FLEX with capcode list.
- **JL1 Chat Android v0.2.24** (public, bilingual download page):
  Audio mode encrypts app-side; Monkey Talkie (Bluetooth) mode keeps
  identity/grid/GPS/key in the radio (app = screen + keyboard, ACK =
  green check on the bubble). BBS tab: JL5 via JL1 radio gateway
  (Audio mode works; Bluetooth needs the firmware extension below)
  plus a separate internet BBS. RP/relayed repeats dedupe to one
  bubble with a repeated symbol.
- Both implement ENC exactly as PROTOCOL.md §Payload encryption,
  including the shared test vector. Studio/site must match
  byte-for-byte; the vector is the contract.
- **SSID identity is landing in the next firmware/app builds**
  (26 December 2026): handheld station `CALL-7` by default (APRS-style
  SSID 7 from JL1's own firmware setting, JL1 Tool menu item 7 —
  fully separate from the APRS decoder/SSID — 0–15, 0 = bare call), full
  identity in header/prefix/ACK/BBS/trailer, bare-call alias answering
  from `CALL-7`, originator plotting for relayed traffic. Published
  v1.0.14/v0.2.24 predate it (bare call = SSID 0). Studio/site/BBS must
  accept `CALL-SSID` before/without breaking when those builds go on
  air — §0 below.

## 0. Station identity (SSID) + originator plotting — read first

Normative: PROTOCOL.md §Identities, §Originator plotting,
§Directed relay and ACK relay.

- [ ] Accept and preserve `CALL[-SSID][@QUALIFIER]` everywhere an
      identity is parsed, stored, displayed or matched: frame src/dst,
      text/ENC prefix, heard/stations, chat threads, ACK/PONG source,
      BBS kinds `0xB/0xC/0xD` src/dst, trailer
      ORIGIN/LAST_RELAY/PATH/GATEWAY, legacy `RP -- ORIGIN:` parse.
      `PD1XYZ` and `PD1XYZ-7` are **separate stations** (separate heard
      entries/chips/chat threads; grouping by base call is display
      only). Never strip `-SSID` for storage or matching.
- [ ] Strict canonical validation, same as firmware/app: uppercase
      ASCII wire form; CALL 2–16 chars `[A-Z0-9]+(/[A-Z0-9]+)*`;
      written SSID `-(1–9|10–15)` only — reject `-0` (SSID 0 = bare
      call), leading zeros (`-07`), above `-15`, lowercase. SSID table:
      0 bare = home/main PC, `-7` = handheld default (both normative);
      `-2` repeater, `-10` internet/BBS gateway, `-15` BBS server,
      `-1` secondary PC, `-5` phone/app, `-9` mobile etc. are JL1
      proposals inside APRS conventions (full table in PROTOCOL.md) —
      never infer role/permission from SSID alone.
- [ ] Addressing/alias: send directed traffic to the full identity
      when known. A station `CALL-7` accepts directed traffic to bare
      `CALL` as for-me and answers (ACK/PONG/CONNECT_ACK/BBS response)
      **from `CALL-7`** to the sender's full identity; traffic to a
      different SSID of the same call is for another station, no ACK.
      Studio must apply the same rule to its own identities and accept
      ACKs from `CALL-7` for messages addressed to bare `CALL`.
      Echo suppression is exact-full-identity only: `PD1XYZ-7` heard by
      `PD1XYZ` Studio is another station — receive/repeat it, do not
      swallow it as local echo. Operator-level (base-call) matching is
      for dedupe/RP display coalescing only.
- [ ] **Originator plotting (hard rule, site client + repeater):** a
      relayed/legacy-RP message plots its **originator** (`PD1XYZ-7`)
      in Stations/heard/chat peer/chip/map/distance/PSK spot (with the
      originator's grid); the repeater (`19XX01`, LAST_RELAY/PATH or
      legacy frame src) appears only in ↻ via/hop/path detail. No
      heard entry, chat thread, chip or PSK spot for the repeater from
      relaying alone, no last-heard/grid/SNR update for it; it becomes
      a plotted station only via its own HELLO beacon/CQ/chat with its
      own grid. Originator last-heard updates marked *via repeater*;
      path SNR is labelled via and never overwrites originator direct
      SNR; no originator grid ⇒ no distance/spot (never substitute the
      repeater's grid).
- [ ] Directed relay: `dst` preserved through the repeater (message
      to `PD1XYZ-7` via repeater = directed chat, peer = originator,
      bare-call alias applies, reply/ACK to originator, never to the
      repeater). Endpoint ACK may be relayed back with the same
      ext-trailer (ORIGIN = ACK sender), dedupe + hop-limit +
      delay/jitter; a repeater **never originates** an ACK and ACKs in
      its own name only as exact-identity endpoint. Phase note:
      broadcast relay first is fine, directed/ACK relay is the defined
      next phase — do not invent another format.
- [ ] PSK Reporter: heard identity stored/shown in full; whether the
      external spot carries `-SSID` or the bare operator call is the
      reporting client's documented choice (app documents its choice);
      spot = originator + originator grid, monitor identity preserved
      locally in full either way.

## 1. ENC takeover checklist (Studio/site)

Normative: PROTOCOL.md §Payload encryption (JL1 ENC).

- [ ] Unit-test the shared test vector first (passphrase
      `jungle-test-key` → key `5979f6df…50fac5`, AAD
      `4a4c31454e433150443158595a0031395858303100123404`, ciphertext
      `f40f14fdf2fee69275b3c8`, tag `18552bfdcf1b03d07d0ab449b1807a20`)
      plus RFC 8439 AEAD/Poly1305 vectors.
- [ ] Key = PBKDF2-HMAC-SHA256(passphrase UTF-8, salt
      `JL1 payload encryption v1`, **8,192 iterations**, 32 bytes).
      Not 50,000 — that reset the handheld (watchdog) and derives a
      different key. Store only the derived key; never store/log/
      display passphrase or key.
- [ ] Flag `0x10`, CHAT/CQ only. Payload core:
      `[prefix_len u8][plain prefix][nonce 12][ciphertext][tag 16]`.
      Prefix = `<IDENTITY> ` / `<IDENTITY> <GRID6> ` / `CQ <IDENTITY>
      [GRID6] ` with the full identity incl. `-SSID` (`PD1XYZ-7 …`) —
      readable, trailing space, **never encrypted**; plaintext =
      operator's words only.
- [ ] AAD exactly: `"JL1ENC1" || src || 0x00 || dst || 0x00 ||
      msg_id u16BE || kind u8`, src/dst as header bytes **including
      `-SSID`** (test vector uses bare `PD1XYZ` = SSID 0 and is
      unchanged; from `PD1XYZ-7` the AAD is
      `4a4c31454e433150443158595a2d370031395858303100123404` and
      ciphertext/tag differ). Never strip an SSID before building the
      AAD. No flags/session/prefix in the AAD (that is what lets a
      repeater relay ENC frames).
- [ ] Nonce never repeats under the key: persisted counter reserved
      before TX, or real-RNG 96-bit nonce. Never reset on key
      clear/re-set; never clone key+counter to another station.
- [ ] Limits: plain ≤ 64 bytes incl. prefix (handheld profile); ENC
      core ≤ 120 bytes (29 overhead + prefix + words). Drop location
      before refusing; refuse whole, **never fall back to plain**
      while ENC is on; single-fragment only.
- [ ] RX: strip extension trailer first, validate `prefix_len`,
      decrypt; on no/wrong key or malformed payload show
      `PD1XYZ-7 JO22NC [encrypted]` — never ciphertext, never crash.
      **ACK directed ENC frames regardless of decryptability**, from
      your full identity (bare-call alias included).
- [ ] ENC send-switch default **off**, with the legal warning at the
      switch: encrypted traffic may not be allowed on amateur/PMR/CB
      bands in many countries (EN + NL, as in the app).
- [ ] Embedded/constrained code paths: PBKDF2 sliced between UI/link
      passes so watchdogs are fed; measure at the lowest clock.
- [ ] Interop test vs radio/app: directed + broadcast each way,
      wrong-key placeholder, ACK-without-key, PSK Reporter still
      spots the readable prefix.

## 2. Relay migration (site/Studio repeater)

Normative: PROTOCOL.md §Relay / multihop (header relay), incl.
byte-for-byte example frames (plain CRC `559C5260`, relayed
`20659523`, ENC+trailer `B021A151`, SSID handheld `278A4B26`, SSID
relayed `C32B2BD8`, directed relay `D59B7543`, ACK relay `9BD424B7` —
use them as unit tests). Originator plotting (§0) applies to the
site client exactly as to the app: plot `PD1XYZ-7`, repeater only in
↻ via detail.

- [ ] **Dual-read first:** parse header relay (flags `0x20|0x40`,
      trailer `[core][ext_body][ext_len]['J']['X']`, version 1, TLVs,
      unknown TLVs skipped, invalid trailer = treat payload as core,
      never crash) **and** legacy `RP -- ORIGIN: text` variants
      (ORIGIN full identity incl. `-SSID`, preserved); dedupe both
      against direct traffic (operator-level base-call match may
      coalesce legacy-bare vs `CALL-7` copies for display); show once
      with ↻ (+ via/hop where the UI supports it), plotted as the
      originator, repeater in relay detail only.
- [ ] **Switch TX to header relay:** re-send the original frame with
      `src`/`dst`/kind/session/msg_id/frag and payload core
      byte-for-byte unchanged; set `0x20|0x40`; append/update trailer
      (hop_count+1, hop_limit−1, default start 3, drop at 0;
      LAST_RELAY = own full identity, PATH append cap 4, ORIGIN =
      originator full identity, ROLE bit 0; optional
      RX_SNR/FREQ_HZ/TIMESTAMP).
      Recompute payload length + CRC-32. Stop composing `RP --` text;
      the repeater identity never goes in `src` again.
- [ ] Eligibility: broadcast CHAT/CQ, plus directed CHAT (dst
      preserved, ACK request preserved for the endpoint) and the
      endpoint's return ACK relay in the multihop phase — same
      trailer/dedupe/hop-limit/delay; **never originate an ACK**, ACK
      relay only for a directed exchange you relayed/heard relayed or
      an already-trailered ACK with hop_limit left. Never
      PING/PONG/BYE/CONNECT/CONNECT_ACK/HELLO/BBS kinds, never own
      exact `src` (same base call, different SSID is not your echo),
      never re-relay legacy RP. No ACK request added on relayed
      broadcast copies. Queue
      behind operator TX, bounded queue + expiry + rate limit,
      delay + jitter, cancel if the same dedupe key is heard already
      relayed (first repeater wins). Default **off**; Stop TX disarms.
- [ ] Dedupe key: `src+dst+kind+msg_id+frag_idx+hash(core)` with
      full identities (trailer excluded), cache with ~10 min expiry,
      bounded size.
- [ ] ENC frames: trailer after ciphertext+tag, strip before
      decrypt, not in AAD; a repeater relays broadcast ENC CHAT/CQ
      without needing the key.
- [ ] **Legacy-off criteria:** legacy TX off as soon as header-relay
      TX ships; legacy RP *parsing* stays for at least a full release
      cycle after RP traffic disappears (harmless to keep forever).
- [ ] Live test: originator `PD1XYZ-7` → repeater `19XX01` →
      listener shows text once plotted as `PD1XYZ-7`, ↻ via `19XX01`,
      and **no heard entry/PSK spot for `19XX01`** from the relay
      alone (it appears only if it also beacons/chats itself); second
      repeater hearing both copies relays neither; old client still
      displays the original text; directed message to `PD1XYZ-7` via
      the repeater ACKs from `PD1XYZ-7` back through the repeater to
      the originator.

## 3. BBS header agreements (JL5)

Normative: PROTOCOL.md §BBS frames (JL5).

- Kinds: `0xB` request (visitor → gateway), `0xC` response
  (gateway → visitor), `0xD` transport ACK (fragment bitmap).
  Directed, window 1; gateway accepts fragments ≤ 180 bytes,
  Bluetooth/handheld path fragments at 64. Public room, **ENC off**
  (refuse/block connecting while ENC is on). Password never on air;
  one-use HTTPS grants bind account/session/identity/gateway/
  operation/command.
- **SSID grant matching (must-do):** visitor identity is the full
  `CALL-7` in `0xB` src / `0xC` dst / `0xD` src-dst / trailer ORIGIN;
  gateway is its full identity or `login@CALL[-SSID]` in dst/src/
  GATEWAY. The BBS server must either match `CALL-7` to the registered
  bare `CALL` account (operator-level match, station identity kept in
  session/log) **or** register `CALL-7` explicitly as a separate
  station identity — pick one deliberately, document it, and bind the
  grant to the exact TX identity. Without this, BBS login via the
  handheld breaks the day `CALL-7` goes on air. Site-repeater
  ORIGIN/LAST_RELAY likewise carry full SSID identities.
- BBS frames may carry the extension trailer: ORIGIN (visitor full
  identity, e.g. `PD1XYZ-7`), GATEWAY (e.g. `login@19XX01` /
  `login@19XX01-10` station), SESSION_BINDING (opaque,
  **non-secret only — never the grant token**), ROLE (bit 1 gateway,
  bit 2 BBS, bit 3 internet-bridge), plus LAST_RELAY/PATH/RX_SNR/
  FREQ_HZ/TIMESTAMP if relayed. This is how a later Android gateway
  passes originator + gateway + session without text tricks.
- Bluetooth route: raw JL1 frame incl. trailer. Firmware extension
  (to build): HELLO caps bit 16 (`CAP_JL1_BBS`), binary JL1 sub-op 5
  TX (`[5][kind 0xB/0xD][dst_len][dst][msg_id u16LE][frag_idx]
  [frag_count][flags][payload_len][payload ≤64]`, radio builds `src`
  from its own full identity `CALL-7`, refuses while ENC on),
  SUBSCRIBE mask bit
  128 → EVENT kind 9 `[9][raw frame]` for received `0xC/0xD`; radio
  ACKs directed `0xC` itself with `0xD`. App side is ready and sends
  nothing to firmware without caps bit 16.
- A plain repeater never relays BBS kinds; only a BBS gateway
  originates/answers/forwards them, within its session rules.
- BBS tab UI: show it in Monkey Talkie (Bluetooth) mode as a client
  once the firmware extension lands (identity in the radio); keep
  the internet BBS clearly separate.

## 4. Still to do (Codex / site side)

0. SSID acceptance everywhere + originator plotting + BBS grant
   matching for `CALL-7` (§0, §3) — before/with the next firmware/app
   builds going on air.
1. Studio ENC (§1) + header-relay dual-read → TX switch (§2),
   directed/ACK relay as the defined next phase.
2. Live JL5 gateway/on-air test with the home station (client
   shipped; no live gateway test yet) and grant-API contract freeze
   (see app docs/BBS-CLIENT.md "Feedback for Codex": version the
   grant/verify contract, gateway frequency/mode in discovery,
   verify window tied to the link).
3. Firmware BBS extension (§3) coordination — app already speaks it;
   radio side is the missing piece for Bluetooth BBS.
4. Optional later: repeater function in the handheld firmware on
   this same header-relay spec (half-duplex, one decoder route —
   honest limits in PROTOCOL.md); heard-list distance/bearing;
   beacons.

## Honest limits

Header relay (incl. directed/ACK relay) is a specification + example
frames, not yet a shipped Studio repeater; legacy RP is what current
Studio builds transmit. SSID identity is specified here and landing in
next firmware/app builds; published v1.0.14/v0.2.24 still send the bare
call, which remains valid SSID 0. ENC is hardware-verified between
radio and app; Studio ENC does not exist until §1 is built and
interop-tested. JL5 has no live gateway/on-air test yet. Identity —
SSID included — is a claim, not authentication, encrypted or not.

---

*JungleLink JL1 © 2026 [DX Jungle](https://dxjungle.nl) (Dev-Monkey).
Try it at [dxjungle.nl](https://dxjungle.nl) — JungleLink Studio is
the reference station. Keep things Monkey Proof. 🍌*
