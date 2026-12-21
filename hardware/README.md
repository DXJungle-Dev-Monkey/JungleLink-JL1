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

The Monkey Talkie 950 Pro JL1 Edition baseline uses simplex FM. Open **JL1 Tool** (menu 0-3-9), or enable its background decoder on slot C (menu 0-4-7). The default JL1 frequency in this firmware is 434.750 MHz; this is an editable firmware preset, not a universal calling frequency or permission to transmit.

The PTT menu offers Event log, Free text, CQ and QRV voice. For compatibility with other JL1 stations, send short printable ASCII broadcasts (maximum 64 characters). The decoder logs received CHAT, CQ and HELLO. Long/fragmented/direct text may appear as a preview or labelled fragment; no portable sessions, ACK, automatic Ping/Pong or RP relay are implemented in this baseline.

See the [public handheld source](https://github.com/DXJungle-Dev-Monkey/Monkey-Talkie-950-Pro/blob/92741a02f190da98b237ee654ae37ad56b61ed20/crates/ferrite-app/src/screens/jl1.rs).

## Studio audio and half-duplex operation

- Test on a common frequency with a second station and use a short known text message first. Avoid clipping the transmit or receive audio path. Select filters that pass the modem's roughly 516–2484 Hz audio spectrum; a narrow filter that happened to work in one field test is not a guaranteed setting.
- With acoustic coupling, use speakers and microphone, and manually key/release PTT. A Studio with supported CAT/PTT can key the radio automatically; the audio monitor alone does not provide automatic RF keying.
- On the current Studio feature branch, a recognized FT-991A with CAT PTT and an FM-family mode can use normal FM for idle/voice receive and temporarily switch to FM-D for JL1 transmission; PTT is released before returning to FM. The mode-switch path has simulated CAT/browser tests; verify actual physical-radio mode restoration before relying on it. Manual PTT and other radio models keep their own operating-mode behaviour.
- Use different TX identities for separate stations (for example Studio 19PD12 and handheld PD1TWO). When testing Ping/ACK/Repeater, release PTT and allow sufficient turnaround time.

[Server and repeater operating guide](../SERVER.md) · [Protocol](../PROTOCOL.md)
