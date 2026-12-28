# Codex handoff — JL1 Studio layout + monkey avatars (match JL1 Chat Android)

**JungleLink JL1 is developed by [DX Jungle](https://dxjungle.nl)
(Dev-Monkey); credits to DXJungle.nl.** This file is the ready-to-use
handoff for the JungleLink Studio (dxjungle.nl) chat surface: give it
the same look and the same monkey-avatar system as the JL1 Chat
Android app, so both tools read as one DX Jungle family. The
normative wire specification stays [PROTOCOL.md](PROTOCOL.md); this
file changes **no protocol** and adds **no radio traffic**.

**Reference implementation:** JL1 Chat Android v0.2.38-test
(28 December 2026, repo `DXJungle-Dev-Monkey/JL1-Android`,
`MainActivity.java` design tokens, `AvatarAssigner`, `VuMeter`,
`SplitSendSequencer`, `MessageDedupe`/`RpRepeat`). Note: that test
build was not yet published to GitHub when this handoff was written,
so the asset bundle that accompanies this document (40 avatars +
banner + mockup + field screenshot) is the source to build from
until the app repo publishes them; after publication the same files
live in the app repo under `app/src/main/res/drawable/`
(`aap_avatar_00.png` … `aap_avatar_39.png`, `jl1_banner.jpg`).
Fictitious example identities throughout: `PD1XYZ`, `PD1XYZ-7`,
`19XX01`. Do **not** copy the names/callsigns from the operator's
mockup image into Studio example data, defaults or screenshots.

## What the operator wants, and why

One recognisable DX Jungle chat in both tools: jungle banner header
with the ape as the face, a dark status strip with real state only,
a light cream chat surface with group-chat rows (round monkey avatar,
sender identity in colour + time, text underneath), yellow accents,
and a dark navigation bar. Every sender gets a monkey from a local
library of 40 heads, fixed for that station, fully offline. The
behaviour that goes with the look (dedupe, split-send, resend, VU
meters) is specified below because the operator field-tested it in
the app and wants Studio to behave the same way, not just look the
same.

## Design tokens (exact values from the app)

```css
:root {
  /* Cream chat surface (v0.2.36 look) */
  --jl1-cream:        #FAF3E1;  /* chat / stations background */
  --jl1-cream-panel:  #FFFDF6;  /* cards, composer field, chips */
  --jl1-cream-line:   #E3D9BE;  /* borders on cream */
  --jl1-ink:          #20301F;  /* primary text on cream */
  --jl1-ink-muted:    #77806C;  /* time, secondary text on cream */
  --jl1-yellow:       #FFC91F;  /* selected chip, Send, active tab */
  --jl1-yellow-text:  #241C00;  /* text on yellow */
  --jl1-red:          #D93A2B;  /* over-limit / failure */
  --jl1-red-bg:       #FDE9E6;  /* over-limit composer fill */
  --jl1-header-bg:    #0B120C;  /* behind the banner */
  --jl1-strip-bg:     #101A12;  /* status strip / VU strip */

  /* Dark jungle panels (settings, BBS terminal, dialogs on dark) */
  --jl1-bg:           #101810;
  --jl1-gradient-top: #193B25;
  --jl1-panel:        #15251B;
  --jl1-tile:         #0E1A12;
  --jl1-line:         #36533D;
  --jl1-green:        #80D94B;  /* "DX" wordmark green, RX dot */
  --jl1-green-2:      #9AF36B;
  --jl1-amber:        #E8BC60;
  --jl1-text:         #F4F7F2;  /* text on dark */
  --jl1-muted:        #A5B7A5;  /* secondary text on dark */
  --jl1-secondary:    #263A2B;
  --jl1-secondary-border: #47644D;
  --jl1-primary-text: #10200C;  /* text on green primary buttons */
}
```

Sender-name colours on cream, picked deterministically per identity
(same station, same colour, every session; this is separate from the
random avatar): hash the full identity with `hash = hash*31 + code`
over its characters, take `(hash & 0x7fffffff) % 8` into:

```
#14532D  #B91C1C  #1D4ED8  #7C2D12
#6D28D9  #0F766E  #A16207  #BE185D
```

Wordmark rule, as everywhere in DX Jungle: **DX** in the green
`#80D94B`, **JUNGLE** in white on dark; the ape is the face; credits
to DXJungle.nl stay prominent, not buried in a footer.

## Layout, top to bottom (chat surface)

Adapt to web/Studio (side navigation or top tabs instead of a phone
bottom bar is fine; keep every existing Studio function reachable —
CAT/PTT, sessions, beacon, repeater, BBS gateway, server mode — this
is a reskin + avatar system, not a feature removal). Studio's UI
language stays whatever Studio already uses.

1. **Banner header.** The supplied `jl1_banner.jpg` (DX Jungle logo +
   ape with microphone) as a full-width header image on
   `--jl1-header-bg`, scaled to cover/crop, never stretched. On wide
   screens cap its height so the chat keeps the space; the banner is
   identity, not content.
2. **Status strip** (`--jl1-strip-bg`, light text), **one line with
   ellipsis** — it must never wrap to two lines and clip (field bug
   in the app). Real data only: link/RX-TX state dot, one short
   status text, frequency + mode as reported by the radio/CAT (or
   modem speed when there is no radio), connection label. **Never
   invent signal-strength bars** or any value the station does not
   actually have. When disconnected/reconnecting, the strip says so
   and is clickable to reconnect immediately.
3. **Channel / station selector.** A horizontally scrolling chip row
   on cream: `Channel` (broadcast, selected = yellow fill with
   `--jl1-yellow-text`), `All messages`, then one chip per known
   station with its full identity (`PD1XYZ` and `PD1XYZ-7` are
   separate chips — different stations, never merged). Unread counts
   as a small red badge on the chip. Chips scroll; the selected and
   newly arrived chip scroll into view. A channel dropdown
   ("Open channel ▾" in the mockup) is an acceptable web equivalent
   only if directed chats stay one click away.
4. **Message rows (group-chat style, not bubbles).** On
   `--jl1-cream`, each message is a row: round monkey avatar at the
   left (~44–52 px, 10–12 px gap), then a header line with the
   sender's full identity in its name colour (bold) + time in
   `--jl1-ink-muted`, then the message text in `--jl1-ink`
   underneath. Own messages use the same row with own avatar and
   identity (marked "(you)" in the app). This is the fix for
   "Channel shows text but not who sent it" — **every incoming row in
   a shared channel names its sender**; a last-heard header alone is
   not enough. On the row, where applicable: ACK state (green check
   "✓ delivered" for directed messages, retry count while retrying),
   RP repeat marker **↻** with "via CALL" as detail (never as raw
   text in the message, see dedupe below), unread dot, split-part
   label ("part 2/3 · waiting" while queued), failure mark + Resend
   action (see below), destination in the identity line in
   All-messages view. Clicking a row may open details (SNR, path,
   raw frame) — details behind a click, clean row by default.
5. **Composer.** Cream panel field with rounded corners, **+** button
   at the left opening Quick Send/templates (template editing stays
   reachable from that chooser), yellow **Send** button at the
   right. A live length counter counts the message **exactly as it
   goes on air**: identity/grid prefix and any encryption overhead
   included, in UTF-8 bytes, against the same limit the radio path
   enforces (64-byte core for plain JL1 chat). Over the limit the
   field turns clearly red (red border + `--jl1-red-bg` fill) and
   the counter says into how many sequential messages Send will
   split it; see split-send behaviour below. Composer and Send stay
   visible above the keyboard / at the bottom of the chat pane.
6. **Navigation.** Dark bar (`--jl1-bg`/`--jl1-header-bg`) with
   Chat / Stations / BBS / Settings (plus Studio's own sections),
   active item in yellow, inactive in light text with icons.
7. **Stations list in the same cream colours** as the chat: cream
   background, dark text, yellow accents, one row/card per station
   with its monkey avatar, identity in its name colour, last-heard,
   grid/distance/bearing when actually known. Clicking a station
   opens its directed chat; a station popup/detail (right-click,
   long-press or a details button) offers **Chat** and **Ping**
   (see ping below) and shows the avatar large.
8. **Settings/BBS** may stay dark jungle panels (terminal feel) —
   in the app they do; only chat, stations and quick-send surfaces
   are cream. Keep the tokens consistent either way.

## Monkey avatars — full specification

- **Library:** the 40 supplied heads `aap_avatar_00.png` …
  `aap_avatar_39.png` (192 px, circular-cropped, transparent
  corners). Bundle them locally with Studio; no CDN, no external
  fetch, works offline. Display round (the files already are).
- **Assignment:** the first time a sender identity is seen, assign a
  **random** monkey chosen from the **least-used** ones — unused
  monkeys first, so different senders get different monkeys until
  all 40 are in use; after that the least-used pool keeps the spread
  even. Pseudocode (mirror of the app's `AvatarAssigner`):

  ```js
  const COUNT = 40;
  function avatarFor(identity) {
    const key = (identity || '').trim().toUpperCase();
    if (!key) return 0;                    // unknown own identity claims no face
    if (key in map) return map[key];       // known station keeps its monkey
    const use = new Array(COUNT).fill(0);
    for (const idx of Object.values(map)) use[idx]++;
    const least = Math.min(...use);
    const candidates = use.flatMap((n, i) => n === least ? [i] : []);
    const pick = candidates[Math.floor(Math.random() * candidates.length)];
    map[key] = pick;
    save(map);
    return pick;
  }
  ```

- **Key = full identity including SSID**, trimmed and upper-cased:
  `PD1XYZ` (home station / repeater PC) and `PD1XYZ-7` (handheld)
  are different stations and may get different monkeys. Never strip
  the SSID, never merge them. The own station also gets a fixed
  monkey under its full identity.
- **Persistence:** `localStorage`, one key, e.g.
  `jl1.studio.avatarMap.v1` holding a JSON object
  `{"PD1XYZ-7": 17, ...}`. The same sender keeps the same monkey
  across reloads and restarts, for as long as the mapping exists.
  On load, validate defensively: drop entries whose index is not an
  integer in `0..39` or whose key is empty; a corrupt/unparseable
  stored value means "start fresh", never a crash — affected
  stations simply get a new monkey next time they are heard.
- **Offline, no protocol:** avatars are a purely local face. Nothing
  about avatars goes over the radio or the internet, there is no
  avatar field in any JL1 frame, and two stations may show
  different monkeys for the same sender. Do not add avatar data to
  beacons, HELLO, BBS or PSK reporting. The avatar is not an
  identity claim and must not be presented as authentication.
- **Where shown:** every message row, station list, station popup,
  channel chips if space allows. Same station, same monkey
  everywhere in the UI.

## Behaviour that must come with the look

These are field-tested in the app (v0.2.36–v0.2.38); Studio should
match them so operators see one consistent tool.

- **Dedupe.** One funnel for incoming messages; a merged duplicate
  creates no new row, no sound, no unread badge, no station entry.
  Cover the matrix: own echo; relay/RP copy merging into the
  original row with **↻** and "via CALL" as detail — the originator
  is plotted/addressed, never the repeater, and grid/`[via … hN]`/
  RP markers/identity prefixes are normalised away before comparing
  (all combinations at once), including relay copies that arrive as
  a long message in two parts where the via annotation only appears
  in the second part; retransmissions re-ACKed but shown once with a
  repeat count; a directed message appearing in its peer chat,
  Channel and All messages as one object; ACKs never becoming rows;
  the same text genuinely sent again later becoming a new row (a
  repeat merges into the newest matching row, within a bounded
  window — the app uses exact-id first, destination discrimination,
  30 minutes for legacy RP/via/trailer); history reload without
  duplicates; own station never plotted as heard, own repeats never
  beeping. A chat text starting with "ACK " is a chat, not an ACK.
- **ACK rules unchanged:** only directed messages are ACKed, by the
  endpoint, from its full identity; broadcast/channel traffic never
  requests or gets an ACK; a repeater never originates an ACK but
  may relay the endpoint's ACK back (PROTOCOL.md §Directed relay and
  ACK relay). Green check on the row means the endpoint's JL1
  implementation received it, not that a person read it.
- **Split-send.** Text over the byte limit splits into sequential
  parts that each fit (own prefix counted per part, split on
  word/character boundaries, emoji/accent safe in UTF-8). Parts send
  **strictly one at a time, in order, automatically**: part N+1 is
  only offered after part N was accepted/queued by the radio path.
  A BUSY answer ("not queued", radio still transmitting or in its
  ACK cycle) parks the part and retries automatically with backoff
  for tens of seconds (app: ~42 s budget) instead of failing to a
  manual Resend — field bug was part 2 failing while part 1 was
  still going out. Waiting parts show their state on the row and
  cannot overtake. Each part is its own row with its own ACK state.
  Text that cannot be split safely is refused with the typed text
  kept. Cap the number of parts (app: 8).
- **Resend.** A message that definitively did not go out (not
  connected, link dropped before acceptance, refusal, split-retry
  budget exhausted) is marked on its row with a **Resend** action on
  the message itself. Resend reuses the same row/destination/text,
  resends only the failed split parts, cannot double-send a part the
  radio already accepted, and survives a page reload. A "no answer"
  timeout gets **no** Resend (the radio may already have queued it —
  duplicate risk); show that state honestly instead.
- **Auto-reconnect.** If the radio/CAT/audio link drops, reconnect
  automatically to the remembered device with backoff + jitter,
  status visible in the strip, strip clickable for immediate retry.
  Reconnecting never retransmits messages by itself and never
  changes the mode/slot the operator selected on the radio (identify
  as JL1 first, then subscribe/claim — connecting must not evict JL1
  for APRS/Hybrid or vice versa).
- **Ping.** Station popup offers **Ping**: a directed PING to the
  full identity, feedback in place ("waiting for PONG", then
  "PONG from CALL · x.x s round trip" measured from actual TX, or a
  clear timeout — app uses 60 s). One ping at a time per station; a
  PONG never becomes a chat row or unread badge. Where a transport
  cannot ping, disable the button with the reason shown instead of
  inventing protocol.
- **VU meters + waterfall (where Studio has audio).** Two bars in
  the status strip, RX and TX, fed with real peak levels: scale
  −60 dBFS floor to 0 dBFS, green normal, yellow from −6 dBFS
  ("hot"), red + **TOO LOUD** at −1 dBFS or any clipped samples,
  peak-hold tick (~1.5 s) with smooth decay. Clicking the VU strip
  opens the full scope+waterfall as a large overlay over the chat;
  clicking beside it (or Esc/close) dismisses it with chat,
  composer and scroll untouched underneath, incoming messages still
  landing. No permanent scope panel eating chat space. Where there
  is no audio path, show no VU bars rather than fake ones.

## Explicitly do not copy

- Mockup example names/callsigns or chat text as Studio data.
- Invented signal strength, distance, grid or battery values —
  display only what the station actually reports.
- The phone bottom-bar literally, if web navigation fits Studio
  better; match colours/rows/avatars, adapt chrome to web.
- Any avatar data on air or online; any new protocol field.
- A second, divergent colour palette: use the tokens above so app,
  Studio, download page and flasher stay one family.

## Acceptance criteria / test list for Codex

1. Chat and Stations render cream with the tokens above; banner,
   one-line status strip, yellow selected chip/Send/active nav;
   every message row shows avatar + coloured identity + time, also
   in Channel with several senders active.
2. New sender gets a monkey; same sender keeps it after page reload
   and browser restart; 40 different senders get 40 different
   monkeys; the 41st reuses a least-used one; `PD1XYZ` and
   `PD1XYZ-7` are separate entries; corrupt `localStorage` mapping
   recovers without crashing; no network/radio traffic for avatars
   (works with the network cable pulled).
3. Own message relayed back via a repeater merges into the original
   row with ↻ via detail — no duplicate row, no raw grid/`[via …]`
   text in the row, no sound/unread; same for an incoming relay
   copy; identical text sent again later is a new row.
4. Directed message gets the green ACK check (also when the ACK is
   relayed back); Channel broadcast never shows ACK state.
5. Over-limit composer turns red with a split count; Send splits
   into parts that go out sequentially and automatically, in order,
   with no manual Resend while the radio is merely busy; ACK state
   per part.
6. Send while disconnected → row marked not-sent with Resend;
   reconnect (automatic, backoff, strip shows it) → Resend sends the
   same row once, no duplicate; reload before Resend keeps the
   Resend state.
7. Station popup Ping shows PONG + round-trip, timeout for a silent
   station, no ping flood on repeated clicks.
8. VU RX/TX move with real audio, yellow when hot, red + TOO LOUD
   when clipping; click strip opens waterfall overlay, click beside
   closes it, chat/composer intact.
9. Credits/backlink to DXJungle.nl prominent; DX green / JUNGLE
   white wordmark; no mockup names/calls in shipped examples.
