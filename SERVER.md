# JungleLink Studio — Server, Ping, Beacon and Repeater

[JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html) is part of [DX Jungle](https://dxjungle.nl), home of the JL1 protocol. JungleLink's optional server mode runs inside the active Studio browser tab, not on a separate internet server. It can make a PC/radio combination a listening and responding JL1 station. Features share the ordinary version-1 radio frame types and can be used without creating a connected session first.

> **Migration note (26 December 2026):** the `RP --` text-prefix
> repeater described below is the legacy behaviour of current Studio
> builds. The published specification in
> [PROTOCOL.md](PROTOCOL.md#relay--multihop-header-relay) replaces it
> with header relay (original frame + RELAYED/EXT_TRAILER trailer, hop
> count/limit, path TLVs, directed CHAT keeping its `dst` and the
> endpoint's ACK relayed back); legacy RP stays parseable for dedupe/↻
> display during the dual-read migration. Station identity follows the
> APRS SSID convention (`CALL-7` handheld, bare call = home/SSID 0, see
> [PROTOCOL.md](PROTOCOL.md#identities)), and clients always plot a
> relayed message's **originator**, never the repeater. ENC and the JL5 public BBS room
> (`public1`, no grant/login/internet required) are likewise specified
> in PROTOCOL.md, with the gateway work order for Codex at the top of
> CODEX-HANDOFF-ENC-RELAY.md. This guide will be
> updated when the Studio repeater switches TX to header relay.

## Quick start

1. Open [JungleLink Studio](https://dxjungle.nl/tech/junglelink-studio.html) and sign in with a complete callsign/locator profile.
2. Select your station TX identity — full identity including SSID where used (home/Studio station normally the bare call, SSID 0; a repeater/gateway station may use its proposed SSID, e.g. `CALL-2` / `login@CALL-10`, see PROTOCOL.md) — frequency, audio devices and supported CAT/PTT setup. Choose an appropriate radio channel and listen first.
3. Start RX; confirm a known short broadcast decodes correctly.
4. Open **Server settings**, choose a mode and/or enable **Repeater**, then select **Apply**.
5. Keep RX active and the tab visible. Use **Stop TX** to disarm automation; check that PTT is released.

| Server selection | Action | Default / setting |
| --- | --- | --- |
| OFF | No automatic Ping/Beacon reply | Default on page load |
| Ping reply | Answer directed PING with PONG | Reply delay 1 / 2 / 3 / 5 s; default 2 s |
| Ping reply + Beacon | Answer PING and periodically send HELLO | Beacon interval 1–60 min; default 5 min |
| Repeater (independent checkbox) | Repeat eligible CHAT as RP | Off on page load; delay 1–30 s, default 5 s |

Repeater can be enabled on its own or combined with either Ping mode. Merely opening the settings dialog does not arm it; Apply saves the chosen settings for the current page. Modes reset to OFF after reload, even when a manual TX identity was retained.

## Ping / Pong

Choose a specific station in To or the heard-station list and send Ping. A station can be tested before Connect. Broadcast/group Ping is not supported. The receiving Studio shows incoming PING even if the server reply is disabled; only an armed and eligible responder sends PONG.

```mermaid
sequenceDiagram
    participant A as Station A
    participant B as Studio B
    A->>B: PING (directed)
    Note over B: Wait for final decoded packet + quiet interval
    B-->>A: PONG + estimated SNR
    Note over A: Remote report and local RX SNR
```

For example, B measures A's incoming PING at approximately +9 dB SNR, and A receives B's PONG at approximately +12 dB SNR. These are **two separate measurements**, showing how each end estimates the received signal, not dBm or S-units.

Studio accepts requests addressed to its active TX identity (full identity incl. SSID), its bare call under the alias rule, profile callsign or Jungle ID (including the combined identity). A reply is sent from the actual station's full identity to the requester's full identity, so a PING to the bare call answered by an SSID station shows that station in the PONG source. Matching IDs do not prove ownership or authentication.

- At most one Ping reply is admitted every 10 seconds globally and once per sender every 30 seconds; sender history is bounded to 200 entries and expires after 10 minutes.
- The reply waits for the configured quiet interval after the last decoded radio packet. Release manual PTT immediately after sending Ping. Studio cannot detect when a remote operator actually released PTT; this is a decoded-packet delay, not carrier sensing.
- The requesting UI marks no reply after roughly 30 seconds. This does **not** prove that the target station is offline: it may have auto-reply disabled, be busy, have different addressing, poor audio or insufficient signal.
- The handheld JL1 Edition does not send PONG (it does auto-ACK directed chat). Use two Studio/radio stations to exercise Ping/Pong.

See [PING and PONG on the wire](PROTOCOL.md#ping--pong).

## Beacon

Periodic identification is enabled by selecting **Ping reply + Beacon**. Beacon is a standard broadcast HELLO frame, not a new type.

A listening station receives the transmitter identity, locator, capability bits and maximum fragment size plus the text `JungleLink beacon`. The handheld logs the HELLO in its event log; Studio adds the sender/grid to its heard-station activity. Chat and CQ text likewise carries callsign and grid by convention — see [PROTOCOL.md](PROTOCOL.md#callsign-and-grid-inside-the-message-text) — so heard stations can be reported and distances calculated from the message text itself.

A first scheduled beacon follows the configured interval (1–60 minutes; 5 by default). Studio skips a due transmission if TX/PTT or the queue is busy, a session or outbound message is active, or a packet was just received (within 5 seconds). Missed intervals are never sent as a batch later. No acknowledgement or delivery claim is made.

## Repeater

The Studio repeater is an optional **one-hop, decode-and-rebroadcast CHAT function**, not an analogue FM repeater and not a mesh routing protocol.

Example: a handheld sends a broadcast.

```text
PD1XYZ-7 > * : bier
```

A PC Studio with TX identity 19XX01, RX on and Repeater enabled waits for the selected delay and may send (legacy form):

```text
19XX01 > * : RP -- PD1XYZ-7: bier
```

Listening clients plot the **originator `PD1XYZ-7`** as the station — heard entry, chat peer, map/distance and any PSK Reporter spot (with the originator's grid) — and show the repeater `19XX01` only in the ↻ via detail. The relayed copy must not create a heard entry, chat thread or spot for the repeater; the repeater counts as a station in its own right only when it also beacons (HELLO) or chats from its own identity, with its own grid. The originator's last-heard updates marked *via repeater*; path SNR never overwrites the originator's direct SNR. The same plotting rule applies to header relay, where `src` already is the originator and LAST_RELAY/PATH carry the repeater. A second repeater must not forward messages beginning with the RP prefix.

### Eligibility and limits

- Only a fully decoded CHAT emitted to the Studio message handler is considered: broadcast/group, or direct CHAT addressed to the local station/its accepted aliases. A CHAT addressed solely to another station is not forwarded by this legacy implementation. (Header-relay specification: directed CHAT is relayed with `dst` preserved — a message to `PD1XYZ-7` via the repeater stays a directed chat with the originator as peer — and the endpoint's ACK may be relayed back; the repeater never originates an ACK and never claims bare-call alias traffic it is relaying.)
- No forwarding of CQ, HELLO/Beacon, Ping/Pong, ACK, CONNECT, BYE or reserved control types.
- The legacy outgoing message is always a new broadcast CHAT to `*` without ACK, preserving the original sender's full identity (incl. SSID) and text in the prefix. Therefore a legacy-repeated directly addressed chat becomes public broadcast text — one of the behaviours header relay fixes by preserving `dst`.
- The policy suppresses an already-RP-prefixed message, and a duplicate source/text (CRC-32 of the text) for 10 minutes. It retains up to 200 deduplication keys and accepts at most one repeat per 5 seconds, independently of the configured TX delay.
- A repeat is skipped when at least 8 items are already queued, or if the prefixed UTF-8 text exceeds the 4096-byte message limit. The delayed response is deferred by subsequent decoded packets; queued delayed frames expire after 60 seconds. There is no guaranteed delivery.
- More than one repeater might hear and repeat an original packet independently. RP does not implement route discovery, hop counts, cross-frequency bridging, end-to-end acknowledgements or network-wide deduplication.

### Using the PC and your own handheld

Use **different active TX identities** — that is what the SSID is for. For example, set Studio to 19XX01 (home, SSID 0) and the handheld to 19XX01-7, or Studio to PD1XYZ and the handheld to PD1XYZ-7: same operator, different stations, no duplicate callsign. A received frame whose source exactly equals the Studio TX identity (full identity incl. SSID) is ignored as a local echo, even if it actually came from another device; the same base call with a different SSID is another station and is received/repeated normally. Directed traffic to the bare call is answered under the alias rule from the full identity. The RX diagnostic indicates when the source matches the active ID.

If your message appears in RX but no repeated message is sent:

1. Check that the **Repeater** box was enabled and **Apply** selected.
2. Confirm active RX, visible tab, valid profile, and distinct TX identities.
3. Send a new short CHAT; waiting at least 5 seconds between accepted repeats avoids the rate limit. Sending the same text from the same source again within 10 minutes can be suppressed.
4. Check for an `RP --` prefix, busy/paused TX, a queued response, audio/PTT errors or an expired delay. For speaker/manual PTT, Studio plays audio but cannot automatically key the physical radio.

## Chat acknowledgements and Connect

These transport features are separate from the optional server settings. Connect creates a session only with a peer accepting incoming connects; sessions and directed threads are keyed by the peer's full identity (`CALL` and `CALL-7` are separate peers). Studio can send direct CHAT without Connect, and **Request ACK** can be enabled for an individual directed message. An ACK — from the endpoint's full identity, possibly relayed back through a repeater — is an indication that the peer's JL1 implementation received all fragments, not proof a person read the message. A repeater never originates that ACK.

A one-fragment-at-a-time half-duplex TX window allows a receiving Studio to return an ACK. Turn Request ACK off for an unacknowledged one-shot send. Broadcast and group chat never request ACK; Stop ACK cancels pending ARQ, while Stop TX stops the TX pipeline, cancels pending radio operations and disables Server/Repeater.

## Automatic TX checklist and limitations

- Enable automatic TX only with a suitable audio/PTT configuration and on frequencies/modes where your operation is permitted.
- Active RX, visible tab, valid signed-in profile and appropriate radio setup are required. Hidden pages suspend server operation; stopping RX or using Stop TX disarms it. A page refresh requires deliberate re-arming.
- RX can continue on a different device from the TX audio path where configured, but delayed packet-based replies cannot guarantee a clear RF channel.
- Verify PTT lead-in, return to receive, levels and selectivity with a second station before leaving the station in server mode.
- This guide describes the feature-branch implementation as of 22 December 2026. It is not a claim of unattended service availability or universal RF compatibility. The JungleBBS gateway (JL5) is a public offgrid room over radio — connect/list/read/post with no internet, grant, login or pairing (identity is a claim; PROTOCOL.md §JL5 public room protocol, Codex work order in CODEX-HANDOFF-ENC-RELAY.md); it has a shipped Android client and a specified gateway protocol, and the live gateway/on-air test is still outstanding; beacons beyond Studio HELLO and heard-list distance/reporting are planned.

[Back to overview](README.md) · [Wire format](PROTOCOL.md) · [Radio setup](hardware/README.md)

