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

## 26 December · A local bench for USB media evidence

We added [ReRouter Media Lab](media-lab/README.md), a localhost-only, read-only companion for the DLNA MediaServer. It exposes only explicitly allowlisted synthetic fixtures and keeps listing, retrieval, SHA-256 integrity, decode, browser playback, transfer time and the explicit untested/unsupported states separate.

The first run re-listed the USB-01 test JPEG through the DMS, retrieved 93,766 bytes with the expected SHA-256, decoded 1024×768 and loaded it in an HTML image preview. This is a browser preview observation, separate from the VLC graphical-player check recorded with USB-01. The eight USB-02 synthetic file types and safe-removal/reinsertion control remain pending until they are actually tested. The app needs no admin login, changes no router setting and has no cloud dependency.
