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

## 27 December · Which other JioFiber models have verified support?

We revisited public sources without touching firmware. OpenWrt main now has device trees and image definitions for JCOW414/JCO4032 and JCOW407/JCOW407-IN (both added 20 August 2026), while the 24.10 and 23.05 branches did not contain those files when checked on 27 December. No JCO110 target was found. A community report for JCOW411 is experimental, and JCOW404 remains evidence-poor.

The [model matrix](docs/jio-model-matrix.md) keeps those levels distinct and lists stock-JCO110 reuse candidates: USB DMS is verified; SMB/FTP are stock-UI candidates not yet tested; USB tethering has no stock-source evidence. Do not cross-flash another board.

## 27 December · Phase 4 preparation

We prepared a reversible wired-AP test using only the existing uplink cable temporarily: it names the Internet outage and CCTV risk, checks against duplicate DHCP/IPv6 advertisements and address conflict, describes a real Internet-route proof with the iPhone path excluded, and a no-reset rollback. Separately we ordered possible reuse by evidence: DMS over Wi-Fi is demonstrated; SMB/FTP are stock-UI candidates not tested; multi-client DLNA remains unmeasured; WDS/repeater/client uplink is not exposed; no JCO110 OpenWrt target exists.

## 27 December · Phase 4C wired-AP attempt — verified on LAN 2

The first cable test used Jio LAN 1 but its Ethernet link LED was dark and no DHCP lease arrived, so we rolled back. After reconfiguring and retrying on Jio LAN 2 with the LED lit, the laptop received a fresh Syrotech DHCP lease. Gateway ping was 5/5 at 2–5 ms, public ping 10/10 at 12–18 ms, source-bound HTTPS returned 200 with an egress IP different from the iPhone USB path, and TTL-limited pings expired at the Syrotech gateway then the ISP gateway. Wi‑Fi-to-LAN bridging with upstream DHCP is therefore demonstrated for this configuration on LAN 2. We rolled the cable and Jio settings back (DHCPv4 Server and IPv4/IPv6 restored; the DHCP domain remains home.arpa because R1.136 rejected a blank domain). USB/DMS discovery over the bridged path and the remote CCTV app were not confirmed. Full sanitised result: [Phase 4C result](docs/phase4c-wired-ap-result.md).
