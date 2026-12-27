# What to test next

| Priority | Question | Evidence needed |
| --- | --- | --- |
| 1 | [USB media without fibre](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/2) | A player opens an original test image on an isolated unit. |
| 2 | [Wired access point](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/1) | The upstream router issues a fresh lease over the spare's Wi-Fi. Reachability follows the cable control. |
| 3 | [Wireless client and board support](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/3) | Exact board and release, with a documented client connection or official board definition. |

## Before calling a feature reproducible

Record one physical result as observed on that revision. Seek an independent repeat with the same controls. Keep contradictory outcomes alongside each other and split by revision where needed.

## Future releases

- Add results from other JCO110 revisions and other gateways in separate rows.
- Publish survey software only after a clean source review and synthetic-data tests.
- Update the [journal](JOURNEY.md) after each verified milestone. No automated upload of device data.

## Measurement tools

- [ReRouter Media Lab](media-lab/README.md) is a localhost-only, read-only DMS bench for allowlisted synthetic files. It records listing, retrieval, integrity, decode and browser playback separately; it does not change router configuration and is not a compatibility claim by itself.
