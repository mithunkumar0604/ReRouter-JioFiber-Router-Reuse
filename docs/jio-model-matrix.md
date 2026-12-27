# JioFiber model compatibility notes

**Desk review checked 27 December 2026.** This is not a flashing guide and not a compatibility guarantee. Only our JCO110 rev 01 unit was physically tested. Hardware revisions and firmware often differ within one model name. Never flash a JCOW414, JCOW407 or JCOW411 image onto a JCO110.

## Model matrix

| Model / alias | Platform reported by public sources | OpenWrt main tree, checked 27 Dec 2026 | Public project evidence | Safe reuse posture |
|---|---|---|---|---|
| **JCO110 rev 01** | JioFiber JCO110; older R1.130 archive: Broadcom BCM6838, big-endian MIPS. Running R1.136. | **No target found.** GitHub code search in openwrt/openwrt returned 0 for JCO110. | This project's measured reports; community issue mentions exist but no board definition or port found. | **Stock only.** Local DMS media serving is verified. Wired AP, repeater and OpenWrt support are not established. |
| **JCOW414 / JCO4032** | Sercomm; EcoNet/Airoha EN7528HU; community docs list MediaTek 2.4/5 GHz radios. | **Present in main as a target.** DTS and image definitions; added 20 Aug 2026 ([commit](https://github.com/openwrt/openwrt/commit/f9002452a65f39d16abb3fae9d9419b7a013e9b5)). Absent from the openwrt-24.10 and openwrt-23.05 branches on that date. | Multiple community projects and hardware reports, e.g. [Asjohn720](https://github.com/Asjohn720/jiofiber-jcow414-openwrt), [UdayKhare09](https://github.com/UdayKhare09/jcow414-openwrt), [Draft-Station](https://github.com/Draft-Station/jcow414-openwrt). Their install paths involve firmware changes and rollback risk. | A **different** unit that needs exact revision checks, backup and recovery. It is not relevant evidence for JCO110. |
| **JCOW407 / JCOW407-IN** | Skyworth; EcoNet EN7528; community docs list MediaTek MT7603E and MT7615E/MT7663 Wi-Fi. | **Present in main as a target.** DTS and image definitions; added 20 Aug 2026 ([commit](https://github.com/openwrt/openwrt/commit/193648a73a472460620c74a96d6496b791185d2c)). Also absent from the 24.10/23.05 branches on that date. | [galaxy338/jcow407-openwrt](https://github.com/galaxy338/jcow407-openwrt) reports an OpenWrt build with GPON WAN and dual-band Wi-Fi. | Separate hardware. Do not treat the JCOW414 image or the JCOW411 port as interchangeable; verify board and recovery before any experiment. |
| **JCOW411** | Community report: Broadcom BCM68782G_A1, dual-core Cortex-A7. | **No target found** in the OpenWrt main tree. | [NaveenBen/jcow411-openwrt](https://github.com/NaveenBen/jcow411-openwrt) is an experimental community port; its notes list known limitations. | Research only. No supported firmware path has been established here. |
| **JCOW404** | No reliable board/SoC evidence reviewed. | **No target found.** | Appears in community issue reports, e.g. [jio-airfiber-ap-toolkit PR #2](https://github.com/aashishsingla567/jio-airfiber-ap-toolkit/pull/2) and [JFxploit issue #3](https://github.com/JFC-Group/JFxploit/issues/3). | Insufficient evidence for any compatibility claim. |

The JCOW401 and JCOW403 strings appear only in isolated community issue/PR references; we did not find a hardware definition or an OpenWrt target to support a row. This matrix therefore does not recommend them. The Jio AirFiber IDU / 6j01 / 6j11 family is a different class of device and is out of scope.

## Upstream source anchors

- JCOW414 device tree: [en7528_jiofiber_jcow414.dts](https://github.com/openwrt/openwrt/blob/main/target/linux/econet/dts/en7528_jiofiber_jcow414.dts), model "JioFiber JCOW414".
- JCOW407 device tree: [en7528_jiofiber_jcow407.dts](https://github.com/openwrt/openwrt/blob/main/target/linux/econet/dts/en7528_jiofiber_jcow407.dts), model "JioFiber JCOW407".
- [Econet image definitions](https://github.com/openwrt/openwrt/blob/main/target/linux/econet/image/en7528.mk) list JCOW414 with alternate name JCO4032 and JCOW407 with alternate name JCOW407-IN.
- The OpenWrt wiki device and ToH pages were behind an automated proof-of-work check during this review and could not be read. The upstream files and their commit records were directly accessible and are the evidence used above. This is a source-level check, not a hardware test.

## Practical stock JCO110 reuse, ordered by evidence

| Option | Status | Evidence / next safe check |
|---|---|---|
| Local DLNA media server from USB | **verified on this unit** | [USB-01 results (PR #4)](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/pull/4) and [USB-02 results (PR #6)](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/pull/6): synthetic JPEG, PNG, MP4 H.264, WebM VP9, WAV, MP3, TXT and PDF all passed listing, retrieval, SHA-256, decode and browser playback. |
| Isolated local Wi-Fi/LAN with DHCP | **partly demonstrated** | The laptop joined the JCO110, got an address and repeatedly reached its gateway with fibre disconnected. This is useful for a local-only bench or isolated devices, but does not establish upstream internet or a wired access point. |
| USB file sharing over SMB or FTP | **candidate, not tested** | The R1.130 stock source contains Network Sharing/Samba UI and an FTP server UI, plus smbd/bftpd service definitions. Enabling a share or FTP server needs an admin change and has not been tested; no claim yet. Treat credentials and files as private. |
| Wired access point | **unresolved** | Earlier isolated work left forwarding/address assignment unverified. Follow the [field guide](field-guide.md); do not infer it from a working local Wi-Fi link. |
| Wireless repeater / client mode | **not exposed in the stock interface we inspected** | No supported client, WDS or repeater option was found earlier. A second client test would be needed before any claim. |
| USB tethering / phone internet uplink | **no stock evidence found** | No "tethering" strings were present in the inspected R1.130 stock UI source. Do not assume the USB port is a supported WAN uplink. |
| OpenWrt on this JCO110 | **no verified target** | No JCO110 target was found in OpenWrt main; the nearby JCOW407/JCOW414 targets are different SoCs and must not be cross-flashed. |

## Guardrails

- Do not flash another model's image, modify the bootloader or use a community root/unlock process on this unit. A settings backup is not a recovery image.
- Prefer the stock, read-only or local-only capabilities above. Public reports from other models are leads, not a compatibility guarantee.
- The safe-removal/reinsertion admin path remains untested on USB-01 and is excluded from this desk review.
