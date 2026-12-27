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

## 26 December · USB media: detection is not the same as playback

On a JCO110 revision 01 with stock R1.136, a spare USB drive was formatted by its owner to an empty exFAT volume and given one original, non-personal 1024×768 JPEG. The normal admin interface then listed the drive as an attached USB device and showed a Storage Devices entry of about 64.2 GB. This was storage recognition, not yet a playback result.

A read-only DLNA/UPnP query found the Jio media server and its ContentDirectory. Under Storage, it returned the test image as an image item with its dimensions and byte size. Fetching that item's resource returned the exact original JPEG bytes; decoding confirmed the file and its colour pattern. This establishes one local USB-media path on this unit. A later read-only DLNA follow-up re-listed the image, retrieved it three times with the same SHA-256, and opened the resource in VLC for four seconds. A direct-DMS visible-rendering check then captured the foreground VLC window and found the four expected quadrant colours. It does not establish safe removal, other drives or codecs, writing, USB networking, repeating or OpenWrt support. The owner's admin session timed out after about three minutes and the router-side removal check was not completed.

- **Unit / control:** JCO110 rev 01, R1.136; owner-formatted exFAT; one generated JPEG; no format or settings save during the run.
- **Observed:** drive listed; DMS advertised; image indexed under Storage; image resource fetched and decoded byte-for-byte.
- **Not observed / limits:** router-side safe removal, GUI player, other files and long-run stability.
- **Detail:** [USB-01 report](experiments/usb-01/report.md) · [issue #2](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/2)


## What would change the verdict?

A repeatable isolated LAN test could establish wired access-point support. Wireless repeating needs separate evidence that the JCO110 itself associates upstream and forwards traffic for a second client. A phone providing internet to a laptop does not satisfy that test.

Future entries should include a date, model and revision, the question, controls, outcome, limitations and a public issue link. Keep earlier corrections visible.
