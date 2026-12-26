# Why the model number matters

[Home](../README.md) · [Test guide](field-guide.md)

| Board | Evidence | Limit |
| --- | --- | --- |
| JioFiber JCO110 revision 01 | The stock interface inspected was R1.136. An older R1.130 archive points to Broadcom BCM6838 and big-endian MIPS. | The archive is a different release. We did not verify the running kernel, memory layout or a recovery image. |
| Sercomm JCOW414 | [OpenWrt's board definition](https://github.com/openwrt/openwrt/blob/main/target/linux/econet/dts/en7528_jiofiber_jcow414.dts) identifies EcoNet EN7528. The [community project](https://github.com/Asjohn720/jiofiber-jcow414-openwrt) describes Ethernet WAN on port four. | Our JCO110 has three Ethernet ports. The board and recovery assumptions differ. |
| Mitrastar GPT-2541GNAC | [Experimental BCM6838 project](https://github.com/danitool/openwrt-bcm6838) reports CPU and storage work. | Its README lists Ethernet, Wi-Fi and GPON as unsupported. A shared chip family does not establish board support. |

[Wireless client discussion on JCOW414](https://github.com/Asjohn720/jiofiber-jcow414-openwrt/issues/8) documents a community fix on that platform. A repository topic tag is weaker evidence than a board definition and physical test.

We found no JCO110 target in the [OpenWrt hardware table](https://openwrt.org/toh/start) checked on 26 December 2026. This can change. If you find one, link to the exact board definition and official support status in a documentation issue. Do not test another board's image. A settings backup cannot recover an unbootable device.


**Observed USB media, JCO110 rev 01 / R1.136 (26 December 2026):** after inserting an exFAT USB drive with one original JPEG, the normal storage page listed the USB volume and the stock DMS ContentDirectory indexed and served that image. This is a local-media observation only — it does not change the board-support table or imply USB networking, repeating or OpenWrt support. [USB-01 report](../experiments/usb-01/report.md).
