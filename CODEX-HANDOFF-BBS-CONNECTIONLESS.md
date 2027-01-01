# Codex handoff — Connectionless Public BBS at the home station / DX Jungle public message box

**JungleLink JL1 is developed by [DX Jungle](https://dxjungle.nl)
(Dev-Monkey); credits to DXJungle.nl.** This file is the ready-to-use
handoff for the home-station / JungleLink Studio / DX Jungle BBS
server implementation. The normative specification is
[PROTOCOL.md](PROTOCOL.md) §BBS frames (JL5), §JL5 public room
protocol (`public1`) and §Connectionless public BBS (1 January 2027);
this file says what already exists, what to build, and in which
order. Fictitious example identities throughout: `PD1ABC`,
`PD1ABC-7`, `PD1XYZ`, `PD1XYZ-1`, `19XX01`.

## FIRST for Codex: host the public message box connectionless — build this

**What the owner wants, and why.** The public BBS room at his home
station (the public message box visitors reach over the ether) must
work **the same way the JL1 Repeater now does**: connectionless.
A visitor sends one normal directed JL1 text message —
`BBS LIST`, `BBS POST hello jungle` — to the gateway identity, and
the gateway answers with one to three short directed JL1 text
messages. **No CONNECT handshake, no WELCOME transfer, no session,
no per-fragment BBS ACKs.** Presentation (welcome screen, menus,
formatting, caching, paging feel) lives in the JL1 Chat app; the
wire stays compact. The owner field-tested this in the repeater on
1 January 2027 ("this is starting to look like it") and wants the
home-station box hosted the same way.

Why: the connected `public1` flow works end-to-end on hardware
(CONNECT/WELCOME/POST/LIST/BYE proven 1 January 2027), but even
after selective-repeat tuning a LIST costs ~15 gateway TX jobs
(per-fragment ACKs + response fragments, excluding CONNECT/WELCOME).
Connectionless LIST is **1 TX message**. Less RF, faster operation,
higher stability, same DX Jungle BBS look in the app.

**Relationship to `public1`.** Connectionless is the **new public
default**. The connected `public1` mode stays as a separate optional
mode for reliable transfer — do not remove it. Both modes share
**one room**: posts made connectionless are visible in connected
LIST and vice versa, with the same persistence, anti-spam and
moderation. No firmware change is needed or allowed for this work:
commands and answers are ordinary directed JL1 text messages over
the existing BLE/companion and audio paths, ENC off.

**Offgrid is absolute.** No internet, no HTTPS grant, no login, no
pairing anywhere in the radio path — not before a command, not per
operation, not as a silent fallback. The room must work with the
internet cable pulled. A later API sync to the DX Jungle site is
sketched at the end of this file as preparation only; it must never
become a dependency of the radio path.

## Exact wire contract

**Command** = one normal directed JL1 text message addressed to the
gateway identity (full `CALL-SSID`, e.g. `PD1XYZ-1`, or its bare-call
alias `PD1XYZ`; the app's gateway entry convention is
`login@CALL-SSID`, the part after `@` is the radio identity).
Message words start with `BBS` (case-insensitive). Bare `BBS` =
`BBS HELP`.

| Command | Answer (directed text message(s) to the sender) |
|---|---|
| `BBS HELP` | `BBS HELP LIST READ <id> POST <txt> USERS INFO NEXT PREV` |
| `BBS LIST` | Page 1, newest first, max 5 posts: lines `#<id> <call>: <text truncated>`, plus `BBS page <p>/<t> NEXT/PREV` **only** when more pages exist. Empty room: `BBS empty - POST <txt>` |
| `BBS NEXT` / `BBS PREV` | Next / previous LIST page (paging state per sender) |
| `BBS READ <id>` | `BBS #<id> <call>: <full text>` |
| `BBS POST <text>` | `BBS posted #<id>` |
| `BBS USERS` | `BBS users: <recently active calls>` |
| `BBS INFO` | `BBS <station> posts=<n> users=<n> connectionless` |
| anything else | `BBS error <reason>` |

Answer rules:

- Every answer message starts with the prefix `BBS `, **except**
  LIST post lines, which are `#<id> <call>: <text>` (the app matches
  both shapes). Keep each answer message within the normal JL1 text
  limit (reference implementation packs ≤52 bytes of words per
  message, well inside the 64-byte text limit incl. identity/grid
  prefix).
- Max **~3 answer messages per command**. Sole exception: `READ`
  of a long post made in connected mode (up to 240 chars) may take
  more messages so the full text survives.
- Answers are directed to the sender's **exact identity incl.
  SSID** (`PD1ABC-7`, never bare `PD1ABC`), from the gateway
  identity the command was addressed to. The app matches answers by
  exact gateway identity incl. SSID — answering from a different
  identity (bare call instead of `-1`) lands the answer in normal
  chat instead of the BBS terminal. **Never strip the SSID**
  anywhere: sessions, rate limits, authorship, paging state.
- Identity is a **claim, not proof** (frame header / message
  prefix). Authors are shown and stored as claimed identities.
  Protect the room with rate limits + owner moderation, not login.
- ENC off for all BBS traffic. Everything is public and readable in
  clear; no private mail, no credentials on air, ever.

## Gateway must-dos (Codex)

- [ ] **Parse** directed text messages to the gateway identity /
      bare-call alias whose words start with `BBS`
      (case-insensitive); dispatch HELP/LIST/READ/POST/USERS/INFO/
      NEXT/PREV per the table. A normal chat sentence that merely
      contains "BBS" later, or broadcast traffic, is not a command
      and keeps normal chat/repeat behaviour.
- [ ] **One shared room** with connected `public1`: same post
      store, ids, persistence across restarts, anti-spam,
      moderation (delete/clear/block) and bounded size (reference:
      newest 200 posts, post max 240 chars connected / fits one
      text message connectionless, 60 s post cooldown per claimed
      identity, daily post cap per identity, duplicate-text
      suppression). A post from either mode appears in both.
- [ ] **Dedupe / retry safety.** Same sender + same message-ID
      (any command) and same sender + identical POST text within
      the dedupe window (reference: 120 s) ⇒ re-send the **cached
      answer**, never re-execute. A retried POST never posts twice;
      a lost answer is recovered by the visitor simply re-sending
      the command. Identical-text dedupe is **POST-only** on
      purpose: repeated LIST/NEXT/PREV is how a visitor refreshes
      and pages. Use existing JL1 message-IDs for correlation
      where available.
- [ ] **TX discipline.** Answers go through the TX queue with
      listen-before-talk (air-busy check) and a turnaround delay
      after the command (reference: 1.5 s, configurable). Never
      answer while a connected-mode response is streaming to
      someone else; queue instead. Existing ACK behaviour for
      other message types is unchanged — connectionless BBS simply
      adds no ACKs of its own.
- [ ] **No loops.** Never answer your own messages; never repeat
      (relay) BBS commands or BBS answers — including ones
      addressed to other gateways; normal chat repeat behaviour is
      unchanged.
- [ ] **Paging per sender.** LIST resets to page 1 (newest first);
      NEXT/PREV move that sender's page only. Page size 5.
- [ ] **USERS** = recently active claimed identities (reference:
      connectionless activity within 30 min + live connected
      sessions), exact identities incl. SSID.
- [ ] **Visibility.** Announce the gateway station with its normal
      HELLO/beacon under its own full identity so visitors see it
      in heard/stations; originator rules apply unchanged.
- [ ] **Operator control.** Connectionless on/off switch (default
      on), room on/off, moderation and limits operator-tunable;
      log lines clearly marked (reference prefix `BBS-CL`) with
      sender, command, answer size and dedupe hits, so field logs
      stay readable. A switched-off room simply does not answer.

## Reference implementation (already built and field-tested)

- **JL1 Repeater** (Windows/Linux, private repo, downloads public):
  branch `feature/bbs-connectionless`, commit `e7d17b3` on top of
  fix6 `c772807` — connectionless server exactly per this contract,
  shared room with connected mode, dedupe, paging, TX queue +
  turnaround, GUI switch + recent-users overview, 274 BBS checks
  green headless incl. simulated visitor over real PCM. **Local
  only, not pushed yet** — ask the owner/Maatje for the branch or
  testbuild if you need to read it; `docs/BBS.md` in that repo
  documents behaviour, settings and the sync preparation.
- **JL1 Chat app**: branch `feature/bbs-connectionless-public`,
  commit `47f9f74` (v0.2.54-test) — connectionless default in the
  BBS terminal, connected mode kept as option, local
  welcome/menu/buttons/cache, real TX/RX/WAIT/ONLINE/TIMEOUT LEDs,
  answers rendered only in the terminal. Also local/not pushed.
- Hardware status, honestly: connected mode is hardware-proven
  end-to-end; connectionless was field-tested by the owner in the
  repeater on 1 January 2027 and approved as the direction
  ("starting to look like it"), with app terminal redraw polish
  still to come on the app side. Your home-station implementation
  still needs its own on-air test with the app.

## Test scenarios (acceptance)

1. `BBS LIST` from a handheld via app → answer in seconds, one
   gateway TX message for a small room, post lines + page line
   correct; empty room → `BBS empty - POST <txt>`.
2. `BBS POST hello jungle` → `BBS posted #<id>`; LIST shows it;
   connected-mode LIST shows the same post (shared room), and a
   connected POST shows in connectionless LIST.
3. Double POST: same message re-sent (retry) and identical text
   again within 120 s → same cached answer, exactly one post.
4. Lost answer: visitor re-sends LIST/POST after timeout → cached
   answer, no duplicate post, no error state.
5. Multiple users paging at once: NEXT/PREV state independent per
   sender; USERS lists both exact identities.
6. Busy frequency: answer waits for air-busy to clear + turnaround,
   no collision with ongoing chat; BBS traffic is never repeated;
   gateway never answers itself or another gateway's commands.
7. Normal JL1 chat and repeater behaviour unchanged; connected
   `public1` CONNECT/WELCOME/LIST/POST/BYE still works.
8. Anti-spam: cooldown, daily cap, duplicate suppression, blocked
   identity and room bound all apply connectionless exactly as
   connected; moderation delete/clear reflects in both modes.
9. Internet cable pulled: everything above still works.

Acceptance = all scenarios pass on air with JL1 Chat
(connectionless default) against the home-station gateway, plus
your automated tests for parse/dedupe/paging/shared-room.

## Later: API sync to the DX Jungle site (preparation only — do not build yet)

The owner wants offgrid posts to later also be offered online via
an API to the DX Jungle site BBS. Contract sketch, to design
properly when he releases it:

- **Offgrid stays authoritative.** The radio room works fully
  without the site; sync is an optional mirror, never in the radio
  path, never a visitor requirement.
- **Post object:** `{id, gateway, call (claimed, exact incl. SSID),
  text, ts, source: "offgrid"|"site", moderation: "ok"|"deleted"|
  "blocked"}`. Dedupe/idempotence key = `gateway + id`, so replays
  after an outage cannot double-post; deletes/clears sync as
  tombstones, moderation always wins over sync.
- **Direction:** gateway pushes new/deleted posts to the site when
  connectivity exists; the site may offer posts back only as
  clearly marked imports under the same length/rate/moderation
  rules. Claimed identities are displayed as claimed, never as
  authenticated site users.
- **Auth** is gateway↔site only (locally configured credentials,
  never in a repo, never on air). Sync is opt-in per station, off
  by default. The repeater already carries this preparation shape
  (`BbsSyncSink` interface, inert `bbs_sync_enabled=0` /
  `bbs_sync_url=` settings, zero network code) — mirror that shape
  at the home station so both gateways sync the same way later.

*Keep things Monkey Proof. 🍌*
