# Research journal

[Home](README.md) · [Next experiments](ROADMAP.md)

## 24 December 2026 · The question

Could a retired JioFiber gateway carry an existing broadband connection upstairs without running Ethernet between floors? Two roles got mixed together at first. An access point receives a wired connection. A wireless repeater needs a working radio link back to another Wi-Fi network. Seeing a network name proves neither.

## 25 December · Testing without fibre

A Windows laptop joined the JCO110, obtained an address and received six replies to six local gateway checks in about 30 seconds. This short run establishes local reachability at one spot. It says little about long-term reliability.

A separate walk upstairs failed to find the spare network in the target area. That was an informal observation. The planned six-position survey remains incomplete. We cannot rank whole-house coverage from one desk measurement.

We compared the model against [other boards](docs/boards.md). The widely shared four-port conversion uses a different board. We left the firmware unchanged.

## 26 December · Where did the internet come from?

We used a phone connected to Windows by USB for internet while the laptop stayed on the JCO110 over Wi-Fi. The operating system routed public web requests through USB and local gateway requests through Wi-Fi. The local page responded and three of three gateway checks succeeded. Sharing and bridging were off.

**Correction to our initial assumption** — a working website on a laptop connected to the spare can be misleading. Test the route, then test a second client without another connection.

We found a BCM6838 experiment for a different board. Its author lists Ethernet and Wi-Fi as unfinished. We found no verified JCO110 image or recovery procedure.

## What would change the verdict?

A repeatable isolated LAN test could establish wired access-point support. Wireless repeating needs separate evidence that the JCO110 itself associates upstream and forwards traffic for a second client. A phone providing internet to a laptop does not satisfy that test.

Future entries should include a date, model and revision, the question, controls, outcome, limitations and a public issue link. Keep earlier corrections visible.

## 27 December · Eight synthetic formats and automatic reindex

We copied eight original synthetic files (below 1 MB) to the same exFAT USB drive as USB-01: JPEG, PNG, H.264 MP4, VP9 WebM, WAV, MP3, TXT and PDF. Windows ejected safely, the drive was reinserted, and the JCO110 DMS re-listed all nine allowlisted items without an admin sign-in: automatic indexing for this controlled set.

A browser-backed read-only Media Lab pass recorded all eight new formats plus the USB-01 control as pass for listing, retrieval, SHA-256 integrity, decode and rendering/playback. The 3 s silent videos and 2 s tones reached their ended events; images loaded at 1024×768 and 800×600; text displayed. The first pass exposed a broken same-origin PDF iframe policy; it was fixed. A later review correctly rejected an iframe load event as proof, so the app now leaves PDF playback untested until the visibly rendered page is confirmed. A screenshot after scrolling showed its four expected bar colours; after that confirmation the run reached 9/9 with no console errors.

Router-side **Unplug Drive** remains pending: the authenticated dashboard showed no attached disk after an idle disconnect, so no UI unmount was claimed. A short 30-minute stability window (four read-only cycles at 10-minute intervals) then returned 9/9 pass each time, 36 item-observations with no failure; this is not an all-night reliability claim. No format or settings change was made.

Details: [USB-02 report](experiments/usb-02/report.md) · [issue #2](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/2)
