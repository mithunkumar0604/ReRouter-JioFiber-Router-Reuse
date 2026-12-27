# Phase 4C · Wired LAN access-point trial — result

**Date:** 27 December 2026. **Outcome: verified on a retry through Jio LAN 2; rolled back after the test.**

This sanitised record contains no private addresses, SSID, credentials, MACs, serials, configuration backup, or raw captures.

## Preflight established

- Syrotech was reached through its normal authorised admin interface. It was operating as a **router, not a bridge**: its PPPoE WAN session was up, and its LAN had a DHCP Server. D‑Link WAN was a DHCP client receiving an upstream gateway and DNS through it.
- Syrotech DHCP covered **all usable host addresses in its /24 except the gateway**; its DHCP Static table was empty. There was no in-subnet address outside the dynamic pool to assign to the Jio.
- With the owner's explicit choice, the Jio kept its **existing separate LAN management subnet/address** instead of taking an address from Syrotech. No Syrotech or D‑Link setting was changed.
- The encrypted Jio configuration backup was available privately; it is not in this repository.
- The live R1.136 IPv6 page exposed no DHCPv6 disable option (the hidden one-option control offered only “DHCPv6 Server”; the visible radios were Server Mode Stateless/Stateful). The live IP Mode page offered **IPv4 only** and **IPv4 / IPv6** modes.
- The active AP's WLAN Partition (`apIsolation`) was **off** in the live Access Points dialog.

## Configuration under test (Jio only)

1. IP Mode: **IPv4 only** (disables the IPv6 LAN stack, DHCPv6 server and router-advertisement capability for the test).
2. LAN IPv4 DHCP Mode: **None**. DHCP Relay remained Disabled. The original LAN address, netmask, Wi‑Fi security and DMS/USB settings were left unchanged.
3. No WAN, GPON, VLAN, Bridge Mode or Wi‑Fi security setting was edited. No D‑Link, Syrotech or CCTV setting was edited.

## First attempt: LAN 1 — failed before DHCP

- The owner moved the existing uplink cable's D‑Link WAN plug to Jio **LAN 1** (Syrotech end left connected; no CCTV cable moved).
- The owner reported that the **Ethernet link LED at LAN 1 was dark**. After releasing the old Jio lease, the laptop received no new DHCP lease (remained APIPA) and had no default route through Jio. The request was rolled back immediately.
- **Interpretation:** a dark link LED is consistent with no physical Ethernet link, so this attempt says nothing about Wi‑Fi-to-LAN forwarding. Do not use the LAN 1 result as evidence that bridging does not work.

## Retry: LAN 2 — success

- After a short rollback the test configuration was re-applied. The owner moved the same cable from D‑Link WAN to **Jio LAN 2**, and reported its **Ethernet link LED lit**.
- Releasing the old Jio lease and requesting a fresh one succeeded: the laptop received a new DHCP lease whose DHCP server and default gateway were the Syrotech LAN gateway. Lease, subnet mask, gateway and DNS were recorded privately.
- Verification on that lease:
  - Source-bound HTTPS to example.com returned **200**; the external egress IP was **different from the iPhone USB path**.
  - TTL-limited source-bound pings expired first at the Syrotech LAN gateway (TTL 1), then at the upstream ISP gateway (TTL 2), confirming the packet path.
  - Gateway ping: **5/5 replies, 0% loss, 2–5 ms**.
  - Public ping via the Wi‑Fi source: **10/10 replies, 0% loss, 12–18 ms**.
  - DNS resolution through the DHCP-supplied DNS server succeeded (two resolvers supplied).
  - IPv6 addresses were absent on the client (the intended IPv4-only state).
  - Local gateway admin page was reachable over the same Wi‑Fi source (HTTP 200).
- **Wi‑Fi-to-LAN bridging with upstream DHCP is therefore demonstrated for this configuration and this unit, on Jio LAN 2.** The positive result is specific to the tested configuration/port; it is one successful trial, not a universal guarantee.

## What was not confirmed

- USB/DMS discovery while bridged: a standard SSDP MediaServer M‑SEARCH sent from the new lease (with the Wi‑Fi multicast interface explicitly selected) got no response. DMS settings were not changed, so this is **unverified**, not proof of breakage. The source/subnet change may affect multicast or the management path.
- Remote CCTV through the owner's app was not independently exercised. The D‑Link Internet path was restored; the owner should confirm the camera view.
- The reason the first LAN port had no link light was not diagnosed (port, seating or cable-path issue). LAN 2 was the successful port.

## Rollback and final state

- The yellow cable was restored to the D‑Link WAN socket. D‑Link Wi‑Fi reacquired its normal lease; gateway ping was 3/3 and a Wi‑Fi-sourced HTTPS request returned **200**.
- Jio settings were restored through the normal admin UI: **DHCPv4 Server Enabled** with the original pool/lease/DNS-proxy values and **IP Mode IPv4/IPv6**. The router was power-cycled after the IP-mode reboot when the SSID did not reappear, as in the pre-test rollback. After switching the laptop back to normal DHCP it received its original Jio lease again.
- **Residual difference:** the original DHCP Domain Name was blank, but R1.136 refuses to re-enable DHCP Server with a blank field (“Enter a valid Domain Name”). It is set to the standard local-only value `home.arpa`. This is the only known remaining config difference.
- No temporary route or static adapter address was left behind; the laptop returned to the normal D‑Link Wi‑Fi.

## Reuse implication

- This is the first positive physical result for the manual “wired LAN access point” configuration: stock Jio with its own separate management subnet, DHCPv4 Server off, IPv4-only, connected to the upstream LAN. Keep the LAN 2 / link-LED finding in future instructions and always confirm link light before changing the upstream DHCP state.
- A second independent repeat is still needed before treating it as a reproducible recipe. See the [pre-test plan](phase4-ethernet-plan.md) and [reuse notes](phase4-reuse-notes.md) for context.