# Phase 4 · reversible wired-access-point experiment

**Prepared:** 27 December 2026. **Status:** plan only. No cable has been moved and no router setting has been changed.

Existing path (supplied by the owner): **Syrotech ISP device → D-Link DIR-615 → CCTV and Wi-Fi**. The JCO110 is a spare with fibre disconnected. There is no spare Ethernet cable.

> **Phase 4C trial result (27 December 2026):** the first attempt on Jio LAN 1 had no link light and no DHCP lease. A retry on Jio LAN 2 succeeded: fresh Syrotech DHCP lease, correct gateway/DNS, source-bound HTTPS and 0% packet loss over 10 pings. See [the result](phase4c-wired-ap-result.md). One successful trial, then rolled back; not yet a general recipe.

## 1. Decision gate — all must be ready before touching a cable

- [ ] Owner is present and accepts a short Internet outage for the home D-Link Wi-Fi and anything on it that needs remote/cloud access.
- [ ] Normal Jio admin session available; no password has been written in the project. Configuration backup downloaded privately and the original settings recorded privately.
- [ ] A self-contained original backup is also available in case rollback through the UI is needed. No factory reset will be used.
- [ ] A candidate static Jio LAN address is confirmed unused in the **Syrotech LAN subnet**: it is outside the upstream DHCP pool and not a gateway, reserved, static or previously seen address. The upstream DHCP range/lease list or a reservation is the authority. A ping timeout is not proof of an unused address.
- [ ] The exact existing Syrotech↔D-Link uplink cable is identified. No cable connected to a CCTV camera, NVR or D-Link LAN port is touched.
- [ ] Baseline recorded: the existing D-Link Wi-Fi has Internet, D-Link LAN/CCTV remains reachable through its existing path, and the owner knows where to restore the uplink immediately.
- [ ] Laptop has both the existing home Wi-Fi profile and the Jio profile, so there is a second way back to each admin page.
- [ ] iPhone USB tether remains available as an out-of-band channel for notes/rollback help, but **it is not the path under test**. It will not be used to claim Internet success.
- [ ] IPv4/IPv6 mode, DHCPv4, DHCPv6 and router-advertisement states on the Jio are read first. If Jio cannot be made to stop advertising IPv6/DHCPv6 to the upstream LAN, stop.

## 2. Risks of borrowing the existing uplink cable

The temporary test requires moving the cable now between the Syrotech LAN port and the D-Link WAN port. That will:

- remove Internet from the D-Link WAN, its Wi-Fi and any device that relies on that upstream;
- interrupt remote/cloud CCTV access and any user who is away from the house; local camera-to-NVR links may keep working, but that must not be assumed or used as the safety net;
- leave the D-Link LAN, CCTV patch leads, D-Link settings and power unchanged. **Do not** disconnect a camera/NVR cable, power-cycle CCTV or log in to change CCTV settings;
- last for the test window only, then the original cable must go back exactly as photographed.

If the owner cannot accept the above, stop without moving anything.

## 3. Proposed single-cable topology (choose only after the preflight)

**Path B: Syrotech LAN → Jio LAN access point.** The borrowed cable will run from one free/known **Syrotech LAN port** to one **Jio LAN port** (not the Jio fibre/GPON port). The D-Link WAN port stays empty while tested. D-Link remains on its own LAN with CCTV, but its WAN/internet and Wi-Fi Internet are down for the test.

Use D-Link-LAN-as-upstream only as a separate future experiment when a second short cable exists; its DHCP range and CCTV risk make it poorer for this window.

## 4. Required Jio configuration (do all of this while Jio is still isolated)

1. Record the original Jio LAN IPv4 address/mask, DHCP mode, IPv6 mode, DHCPv6/RADVD, SSID/security and lease settings privately.
2. Make a normal Jio configuration backup privately. Do not publish or commit the backup.
3. Change the Jio **LAN IPv4 address** to the confirmed-unused Syrotech-subnet address with the matching netmask. Do not use the Syrotech gateway, D-Link WAN address, Jio's old address, a candidate inside the upstream DHCP pool, or a broadcast address. Verify the admin page is reachable at the new address while still on the isolated Jio Wi-Fi.
4. Set **DHCPv4 Mode = None**. Do not use DHCP Relay. Do not enable another DHCP server on the path.
5. Stop Jio IPv6 advertisement on the upstream LAN: select IPv4-only IP mode if available; otherwise set DHCPv6 Mode = None and disable/confirm RADVD and its Managed/Other flags. If this cannot be verified, stop.
6. Create a distinct temporary WPA2/WPA3-secure test SSID (record the passphrase privately); leave WPS off/unchanged as appropriate. Do not enable WLAN Partition. Do not change the LAN bridge or VLAN membership for the first test.
7. Leave WAN, Bridge Mode, VLAN tagging and optical settings alone. This is a LAN AP, not a WAN/bridge change. If the UI says Bridge Mode would map a LAN port to WAN, do not use it.
8. After changing the LAN IP while the Jio is isolated, verify with the laptop on Jio Wi-Fi that the admin page opens at the new address; record a private static-address fallback in case the old lease is lost. Then set DHCPv4 Mode to None and do not reconnect until the upstream cable is in place. Do not lose the only route back.

## 5. Cable move and verification

1. Photograph the two cable ends and port labels privately; do not publish the photo.
2. Unplug only the Syrotech↔D-Link uplink cable. Leave its D-Link WAN end unplugged during the test and do not plug it into Jio WAN/GPON.
3. Plug one end into the chosen Syrotech **LAN** port and the other into a Jio **LAN** port. Exactly one cable between the two boxes. No loop, no second cable.
4. Connect the laptop to the new Jio Wi-Fi. Verify:
   - it gets a fresh lease from **Syrotech/upstream DHCP** (not Jio—Jio DHCP is None); inspect lease server/gateway/mask/DNS privately;
   - default gateway is the Syrotech LAN gateway; DNS works;
   - ping the upstream gateway, then perform an actual Internet request. To exclude the iPhone path, temporarily unplug/disable USB tethering for this check or bind the request to the Wi-Fi interface; do not change the default route unless recorded and reversible;
   - successful request to a public site returns HTTP 200 and a route trace's first hop is the Syrotech gateway;
   - Jio management still opens on its new LAN address from the same Wi-Fi;
   - an optional second client (phone) obtains an upstream lease and loads the same public page.
5. Run a short ReRouter Lab read-only session while the laptop is on the Jio test SSID. Record the timestamp privately; no client identifiers go into the public report.
6. Confirm D-Link/CCTV loss is limited to the expected uplink outage: do not change their configuration. Restore the original cable now if any unexpected failure affects local CCTV/NVR operation.

## 6. Failure detection / stop conditions

Stop and roll back immediately if any of these occurs:

- Jio still offers DHCP/DHCPv6/RA on the upstream LAN, or an address collision/ARP conflict is suspected;
- the laptop gets no lease, a lease from Jio, a wrong subnet/gateway/DNS, or no actual Internet via the Jio Wi-Fi path;
- more than one upstream DHCP server is observed, or the upstream gateway becomes unreachable;
- the admin IP of Jio or the existing D-Link/CCTV local access disappears unexpectedly;
- a cable/port is uncertain, a second cable is suggested, or any CCTV equipment/settings would need to change.

If any condition fails, disconnect the borrowed cable from Jio, carefully restore the original Syrotech→D-Link uplink, and follow rollback below. Do not factory-reset, do not attempt firmware fixes, and do not make more changes to “make it work”.

## 7. Rollback (reversible, no reset)

1. Disconnect the temporary cable from the Jio LAN port and the Syrotech port.
2. Reconnect the original uplink cable exactly as photographed (Syrotech LAN → D-Link WAN). Confirm the home Internet/Wi-Fi and CCTV path are back as in the baseline.
3. Rejoin the Jio SSID; restore the saved Jio backup through the normal admin path, or re-enter the recorded original LAN IP, DHCP Server, IPv6 mode, DHCPv6/RADVD and Wi-Fi values.
4. Confirm Jio admin at its original address, its original Wi-Fi, and the original home path. Reboot only if the normal UI asks; never factory-reset.
5. Record the rollback result privately. Publish only sanitized success/failure facts (no addresses, SSIDs, MACs, serials, raw logs or screenshots).

## 8. Expected evidence levels

- **Setup page present** → not yet proof.
- **Client gets an upstream DHCP lease and loads a public HTTPS page via Jio Wi-Fi with the iPhone path excluded** → actual Internet route through the wired AP.
- **Both Jio admin and an upstream LAN host reachable, CCTV/D-Link unchanged after rollback** → supporting controls.
- Only that evidence supports “JCO110 works as a wired access point on this tested revision.” Anything less remains partial or untested.
