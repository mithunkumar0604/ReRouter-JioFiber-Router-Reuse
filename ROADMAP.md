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

## JioFiber model and reuse map

[JioFiber model compatibility notes](docs/jio-model-matrix.md) record upstream main-tree targets for JCOW414/JCO4032 and JCOW407/JCOW407-IN. JCOW411 is only a community experiment; no JCO110 target was found. Stock-JCO110 reuse candidates are ranked there — DMS is verified, SMB/FTP is untested, and USB tethering has no stock evidence.

## Phase 4 preparation (27 December 2026)

- [Reversible wired access point plan](docs/phase4-ethernet-plan.md) — preconditions, service/CCTV risks, DHCP/IP conflict prevention, actual-route proof, failure detection and rollback.
- [JCO110 reuse possibilities, evidence table](docs/phase4-reuse-notes.md) — demonstrated DMS, untested SMB/FTP candidates, multi-client test, and no-exposure wireless uplink.

## Phase 4C wired-AP trial (27 December 2026)

- [Wired-AP trial result — verified on Jio LAN 2](docs/phase4c-wired-ap-result.md) — LAN 1 had no link light; LAN 2 retry obtained a Syrotech DHCP lease, correct gateway/DNS, source-bound HTTPS and 0% ping loss. Rolled back.
