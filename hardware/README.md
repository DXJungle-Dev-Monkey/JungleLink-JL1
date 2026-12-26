# Radio setup

Operator observations from DX Jungle field tests. Start with a short known
message and check the decoded text at the receiving station.

| Radio | Starting point | Observation |
| --- | --- | --- |
| Icom IC-7300 | FM-D with FIL1 | Selecting the wide filter restored decoding. USB-D also decoded with FIL1 on HF. |
| Yaesu FT-991A | 1,500 Hz receive bandwidth | 500 Hz worked on a steady signal without fading. |
| Monkey Talkie 950 Pro | JL1 Tool, simplex FM | Use the handheld firmware for audio processing. |

## Icom IC-7300 USB audio

| Control | Setting |
| --- | --- |
| ACC/USB Output Select | AF |
| ACC/USB AF Output Level | 50% |
| ACC/USB AF SQL | OFF (OPEN) |
| ACC/USB AF Beep/Speech | OFF |
| DATA MOD | USB |
| USB MOD Level | 50% |

For HF start with USB-D. On 70 cm use FM or FM data on a radio that supports
that band. The IC-7300 settings above apply to its own supported bands.

## Handheld JL1 Edition

The Monkey Talkie 950 Pro JL1 Edition (v1.0.9 in the DX Jungle [web flasher](https://dxjungle-dev-monkey.github.io/Monkey-Talkie-950-Pro/), beside pinned Stable v1.0.5) runs JL1 as a background decoder on slot C, like the P2000 pager: enable it with menu 0-4-7 and slot C parks on the JL1 frequency, speaker muted, raw audio to the decoder, while the radio stays a normal handheld. P2000 FLEX is the default decoder on fresh setups; JL1 and the pager share slot C, so one runs at a time. The default JL1 frequency is 434.750 MHz FM; this is an editable firmware preset, not a universal calling frequency or permission to transmit. The frequency can be set anywhere the radio transmits (18–64 MHz including 11 m, 10 m and 6 m, 136–174, 200–260, 400–520 MHz; 29.600 MHz 10 m preset at menu 0-4-7-5), and menu 0-4-7-6 opens receive-only HF decoding across the full HF range, like SSTV reception. Below 64 MHz transmit power starts Low; a stock whip is not an 11/10/6 m antenna, so use a real antenna for those bands.

The PTT menu offers Event log, Free text, CQ and Quick Send (16 templates with your full station identity prepended — `CALL-7` by default, APRS SSID 7 for the handheld — persistent favourite sent directly with PTT). Directed messages to `CALL-7` or to your bare call are auto-ACKed from `CALL-7`, also in the background; broadcasts never are. Send location (menu 0-4-7-7: Off / Grid / Grid+GPS, default Off) appends your grid, and optionally GPS coordinates, per the [text convention](../PROTOCOL.md#callsign-and-grid-inside-the-message-text). For compatibility with other JL1 stations, send short printable ASCII broadcasts (maximum 64 characters). The decoder logs received CHAT, CQ and HELLO with full text (up to 256 characters); long/fragmented text appears per labelled fragment. No portable sessions, automatic Ping/Pong or RP relay on the handheld.

Flashing: the web flasher offers the catalogue builds and a local `.ffw` picker for test builds, and can recover an interrupted update (layout 255) by reinstalling the same file; settings and calibration are never written.

See the [public handheld source](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/92741a02f190da98b237ee654ae37ad56b61ed20/crates/ferrite-app/src/screens/jl1.rs).

## Studio audio and half-duplex operation

- Test on a common frequency with a second station and use a short known text message first. Avoid clipping the transmit or receive audio path. Select filters that pass the modem's roughly 516–2484 Hz audio spectrum; a narrow filter that happened to work in one field test is not a guaranteed setting.
- With acoustic coupling, use speakers and microphone, and manually key/release PTT. A Studio with supported CAT/PTT can key the radio automatically; the audio monitor alone does not provide automatic RF keying.
- On the current Studio feature branch, a recognized FT-991A with CAT PTT and an FM-family mode can use normal FM for idle/voice receive and temporarily switch to FM-D for JL1 transmission; PTT is released before returning to FM. The mode-switch path has simulated CAT/browser tests; verify actual physical-radio mode restoration before relying on it. Manual PTT and other radio models keep their own operating-mode behaviour.
- Use different TX identities for separate stations — the APRS SSID convention does this: Studio/home station bare call (SSID 0), handheld `CALL-7` (for example Studio 19XX01 and handheld 19XX01-7, or PD1XYZ and PD1XYZ-7; fictitious examples). Directed traffic to the bare call is answered by the handheld from `CALL-7`. When testing Ping/ACK/Repeater, release PTT and allow sufficient turnaround time. A relayed message is plotted as its originator, not the repeater.

[Server and repeater operating guide](../SERVER.md) · [Protocol](../PROTOCOL.md)

