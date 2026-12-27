# What to test next

| Priority | Question | Evidence needed |
| --- | --- | --- |
| 1 | [USB media without fibre](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/2) | **One-pass result 26 Dec:** stock DMS indexed and served an original test JPEG on a JCO110 rev 01 / R1.136. Graphical playback in VLC was also observed on follow-up; router-side safe removal and other drives/files remain open ([USB-01 report](experiments/usb-01/report.md)). |
| 2 | [Wired access point](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/1) | The upstream router issues a fresh lease over the spare's Wi-Fi. Reachability follows the cable control. |
| 3 | [Wireless client and board support](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/3) | Exact board and release, with a documented client connection or official board definition. |

## Before calling a feature reproducible

Record one physical result as observed on that revision. Seek an independent repeat with the same controls. Keep contradictory outcomes alongside each other and split by revision where needed.

## Future releases

- Add results from other JCO110 revisions and other gateways in separate rows.
- Publish survey software only after a clean source review and synthetic-data tests.
- Update the [journal](JOURNEY.md) after each verified milestone. No automated upload of device data.
