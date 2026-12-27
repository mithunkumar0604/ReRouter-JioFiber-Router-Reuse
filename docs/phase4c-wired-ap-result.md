# Phase 4C · Wired LAN access-point trial — result

**Date:** 27 December 2026. **Outcome: not demonstrated; rolled back.**

This is the sanitised record of the first owner-authorised cable test. No private addresses, SSID, credentials, MACs, serials, configuration backup, or raw captures are included.

## What was established before the cable move

- Syrotech was reached through its normal authorised admin interface. It was operating as a **router, not a bridge**: its PPPoE WAN session was up, and its LAN had a DHCP Server. D‑Link WAN was a DHCP client receiving an upstream gateway and DNS through it.
- Syrotech DHCP covered **all usable host addresses in its /24 except the gateway**; its DHCP Static table was empty. There was no in-subnet address outside the dynamic pool to assign to the Jio.
- With the owner's explicit choice, the Jio kept its **existing separate LAN management subnet/address** instead of taking an address from Syrotech. No Syrotech or D‑Link setting was changed.
- The encrypted Jio configuration backup was available privately. It is not in this repository.
- The live R1.136 IPv6 page exposed no DHCPv6 disable option: a hidden one-option control offered only “DHCPv6 Server”; the visible radios were Server Mode Stateless/Stateful. The live IP Mode page offered **IPv4 only** and **IPv4 / IPv6** modes.

## Configuration tested (Jio only)

1. IP Mode: **IPv4 only**. This removed the IPv6 LAN stack, DHCPv6 server and router-advertisement capability for the test without changing WAN/VLAN/Bridge Mode.
2. LAN IPv4 DHCP Mode: **None**. DHCP Relay remained Disabled. The original LAN address, netmask, Wi‑Fi SSID/security and DMS/USB settings were left unchanged.
3. No WAN, GPON, VLAN, Bridge Mode, Wi‑Fi security or DMS setting was edited. No D‑Link/Syrotech/CCTV setting was edited.

## Test and result

- The owner moved the existing uplink cable's D‑Link WAN plug to a Jio LAN port. The Syrotech end was left connected. No CCTV cable was moved.
- The laptop stayed on the Jio Wi‑Fi, had its old lease released, and requested a new one. It **never obtained a DHCP lease**: the IPv4 address remained self-assigned (APIPA), no default gateway via Jio appeared, and no Internet request could be made over that path.
- Repeated DHCP renewal checks did not change that result. The test therefore failed at the first client-lease gate; HTTPS, DNS, packet-loss, DMS and local-management checks over the Jio path were not reachable to measure.
- On the first failure signal, the owner was told to restore the cable. The experiment did not continue while the home network was down.

**Interpretation:** the tested configuration did not demonstrate Wi‑Fi-to-LAN forwarding with upstream DHCP. It does not prove the hardware cannot do it. The cause could be bridge/WLAN-to-LAN behaviour, DHCP broadcast not crossing the path, port/link wiring, or a configuration quirk. That was not investigated while the cable was in test position.

## Rollback and verification

- The yellow cable was restored to the D‑Link WAN socket. D‑Link Wi‑Fi reconnected, received its lease, and a Wi‑Fi-sourced HTTPS request returned 200.
- Jio LAN Settings were restored: DHCPv4 Server re-enabled with the original pool/lease/DNS-proxy values, and IP Mode returned to IPv4/IPv6. LAN Information then showed **IPv4 DHCP Server Enabled**, **IPv6 DHCP Server Enabled**, the original LAN address and the original IPv6 addresses.
- The laptop was switched back from temporary static testing to normal DHCP and successfully obtained a fresh Jio lease. It was then returned to the normal D‑Link Wi‑Fi, where a final Wi‑Fi-sourced HTTPS request returned 200.
- **Residual difference:** the original DHCP Domain Name was blank, but R1.136 refused to re-enable DHCP Server with a blank field (“Enter a valid Domain Name”). It was set to the standard local-only value `home.arpa` to complete rollback; everything else was restored as recorded. This is the only known config difference.
- Remote CCTV access through the owner's app was not independently exercised. The D‑Link WAN/Internet path is restored; the owner should confirm the camera app. No CCTV equipment/settings were changed.

## Evidence boundary and next test

- Retest only after adding read-only link-state/port diagnostics on the Jio side during the cable window and trying a second known LAN port if needed.
- Do not promote this configuration to a verified wired-AP recipe. A failed attempt is useful negative evidence; it is not a general “JCO110 cannot be an access point” conclusion.
- The previous [Ethernet plan](phase4-ethernet-plan.md) and [reuse notes](phase4-reuse-notes.md) remain background; this result supersedes their unexecuted status for this one configuration.