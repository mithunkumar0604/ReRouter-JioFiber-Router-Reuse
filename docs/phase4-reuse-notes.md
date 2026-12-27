# Phase 4 · JCO110 reuse possibilities — evidence and open tests

**Prepared 27 December 2026.** This separates what has actually been demonstrated on the JCO110 rev 01 / R1.136 from controls seen only in the stock R1.130 source and from speculative ideas. It is not a supported-feature list.

| Possibility | Evidence class | What is actually known | Safe next check |
|---|---|---|---|
| Wireless USB storage through DLNA | **Demonstrated (read-only)** | With the USB drive in the JCO110 and no admin login, the DMS advertised over WiFi and served synthetic JPEG, PNG, H.264 MP4, VP9 WebM, WAV, MP3, TXT and PDF. All were listed, retrieved with matching SHA-256, decoded and rendered/played. | Test a second simultaneous client and a longer session; do not expose beyond the local network. |
| Offline media library | **Demonstrated (single client)** | Works with the optical WAN down. It is an isolated LAN service; no Internet is needed for local media. | Add metadata/catalogue only after a clean, consent-based design; do not scan personal files. |
| SMB file sharing | **Stock control candidate — untested** | R1.130 source contains the Network Sharing page, Samba configuration code and an smbd service definition. No share was enabled or tested. | With the owner present, enable only a test share of synthetic files, set a private credential, verify from a normal client, then turn it off. Do not expose on WAN. |
| FTP file sharing | **Stock control candidate — untested** | A stock FTP Server page and bftpd service definition are present in the R1.130 source. The feature is disabled/unverified on R1.136. | Same guarded test as SMB; use a test credential and local-only access. Never port-forward FTP. |
| USB printer sharing | **No stock evidence found** | No printer-related string/menu page was found in the R1.130 menu and page source. Do not claim it. | Only if a later official page exposes it; do not try hidden services. |
| Multi-client DLNA streaming | **Standards-plausible — not tested** | DLNA/HTTP supports multiple clients in principle and the server advertised ContentDirectory. Our tests used one laptop; no concurrency or per-client limit was measured. | Two ordinary LAN clients fetch the same test file concurrently; record both hashes and playbacks. No Internet needed. |
| WiFi-only local lab network | **Demonstrated partly** | With fibre disconnected the JCO110 supplies a WLAN, DHCP lease and local gateway access. It is not a perimeter firewall or an Internet uplink. | Keep it isolated; do not place trusted devices on it expecting security. |
| Ethernet-based access point | **Open physical test** | Stock UI has static LAN IP/DHCP controls. LAN→WLAN forwarding, DHCP safety and the actual Internet route are unproven. No cable is available except the temporary uplink borrow described in the plan. | Follow the [reversible Ethernet plan](phase4-ethernet-plan.md) when owner and cable window are available. |
| Wireless client / repeater / WDS uplink | **Not exposed in the stock interface inspected** | No WDS, repeater or wireless-client mode page/string was found in R1.130 menu/page source or the earlier menu captures. Driver support alone is not a supported mode. | Do not attempt hidden modes; revisit only if an official firmware page exposes it. |
| Exact-model OpenWrt / Open source firmware | **Different models only** | OpenWrt main has targets for JCOW414/JCO4032 and JCOW407/JCOW407-IN; JCOW411 is a community experiment; no JCO110 target was found. | Read the [model matrix](jio-model-matrix.md); never cross-flash a different board. |

## Next tests, in safe order

1. **Multi-client DMS read** on the isolated Jio WiFi with two ordinary clients and synthetic test files only (no admin changes).
2. **SMB/FTP candidate** only with an owner present and after backup; do not enable either while the WAN path or credentials are unclear.
3. **Wired access point** only with the full preflight and the borrowed cable plan; the actual Internet route must be shown with the phone-USB path excluded.
4. **Longer stability** is optional; the 30-minute low-frequency window is recorded but is not an all-night claim.

## Guardrails

- No factory reset, firmware flashing, credential extraction or hidden authentication path is part of these ideas.
- Do not use the Jio standard WiFi as a trusted guest network; there is no evidence of client isolation.
- Do not put private media into a share for testing; use the designated synthetic files only.
- WiFi range measurements from ReRouter Lab do not prove where an AP would cover; run a new read-only session at the proposed location after any successful setup.
