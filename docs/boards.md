# Why the model number matters

[Home](../README.md) · [Test guide](field-guide.md)

| Board | Evidence | Limit |
| --- | --- | --- |
| JioFiber JCO110 revision 01 | The stock interface inspected was R1.136. An older R1.130 archive points to Broadcom BCM6838 and big-endian MIPS. | The archive is a different release. We did not verify the running kernel, memory layout or a recovery image. |
| Sercomm JCOW414 | [OpenWrt's board definition](https://github.com/openwrt/openwrt/blob/main/target/linux/econet/dts/en7528_jiofiber_jcow414.dts) identifies EcoNet EN7528. The [community project](https://github.com/Asjohn720/jiofiber-jcow414-openwrt) describes Ethernet WAN on port four. | Our JCO110 has three Ethernet ports. The board and recovery assumptions differ. |
| Mitrastar GPT-2541GNAC | [Experimental BCM6838 project](https://github.com/danitool/openwrt-bcm6838) reports CPU and storage work. | Its README lists Ethernet, Wi-Fi and GPON as unsupported. A shared chip family does not establish board support. |

[Wireless client discussion on JCOW414](https://github.com/Asjohn720/jiofiber-jcow414-openwrt/issues/8) documents a community fix on that platform. A repository topic tag is weaker evidence than a board definition and physical test.

We found no JCO110 target in the [OpenWrt hardware table](https://openwrt.org/toh/start) checked on 26 December 2026. This can change. If you find one, link to the exact board definition and official support status in a documentation issue. Do not test another board's image. A settings backup cannot recover an unbootable device.

For a dated comparison of JioFiber models, upstream main-tree targets and stock-JCO110 reuse candidates, see the [JioFiber model compatibility notes](jio-model-matrix.md). This is a desk review and not a flashing guide.
