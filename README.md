# ReRouter · JioFiber JCO110 reuse

Can an old JioFiber gateway extend Wi-Fi upstairs without a cable? We started with one spare **JCO110**, disconnected fibre and a simple test. A laptop joined its Wi-Fi and reached the gateway. That proved local Wi-Fi works. Getting internet into the box is a separate problem.

**Current verdict · 26 December 2026**  
For an upstairs wireless repeater, we found no supported setup on the stock interface we inspected. For a wired access point, one decisive test remains. No compatible OpenWrt image has been verified.

[Offline report builder](report.html) · [Field guide](docs/field-guide.md) · [Research journal](JOURNEY.md) · [Roadmap](ROADMAP.md) · [Report a result](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/new/choose)

## What are you trying to do?

| Goal | JCO110 status | What we know |
| --- | --- | --- |
| Use Wi-Fi without active fibre | **Observed** | A client received an address and reached the local gateway. |
| Extend another router's Wi-Fi without Ethernet | **No exposed mode found** | We found no client, WDS or repeater option. Some pages remain unverified. |
| Use a LAN port as an internet WAN port | **No exposed mode found** | A GPON bridge setting alone does not demonstrate this capability. |
| Use a LAN cable to provide Wi-Fi | **Untested** | We need to verify forwarding and address assignment on an isolated bench. |
| Play local media from a USB drive | **Untested** | A media-server menu exists. Mounting a drive and playing a file are separate tests. |
| Install OpenWrt | **No verified target** | See the [board comparison](docs/boards.md) before assuming a similar model will work. |

**27 December update:** [USB-02](experiments/usb-02/report.md) added eight synthetic file types. All were indexed, served, hash-verified, decoded and played by the stock DMS and a browser on the same JCO110 unit. Router-side Unplug Drive remains pending.

## Try a two-minute check

1. Use a spare unit you are authorised to test. Leave your working router and cables alone.
2. With the spare disconnected from fibre and Ethernet, join its Wi-Fi using your own credentials. Stay connected if your device warns that internet is unavailable.
3. Find the gateway shown in the connected network's details. Open its local page. A login screen is enough. No sign-in or settings changes are needed.
4. Repeat from the room you want to cover. Record whether the network appears, whether you can join and whether the local page reloads. These are three different results.

A browser may still load websites over mobile data. That does **not** prove the spare supplied internet.

## Help answer the next question

Can a Wi-Fi client on a JCO110 get an address **from a separate router over LAN** with fibre disconnected? Start with the [isolated test criteria](docs/field-guide.md). Failed tests are useful too.

This first release contains field notes, test procedures and a local report builder. Download the HTML file and open it locally to prepare a short, text-only result. The Windows survey dashboard is outside this release. No firmware or router modification tools are distributed.

Read [contribution rules](CONTRIBUTING.md) before sharing results. Keep credentials, screenshots, labels and raw logs private. Independent community project, unaffiliated with Jio or OpenWrt.
