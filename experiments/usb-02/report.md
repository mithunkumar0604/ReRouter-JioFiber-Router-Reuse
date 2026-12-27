# USB-02 · synthetic media compatibility and reindex check

**Date:** 27 December 2026
**Unit:** JioFiber JCO110, hardware revision 01, stock firmware ARCTF1_JCO110_R1.136.
**Status:** all eight new synthetic files were indexed by the stock DMS, retrieved, SHA-256 checked, decoded and rendered/played in a browser; the original USB-01 image still passed.

**Related issue:** [JCO110 · Does USB media playback work offline?](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/2)

## Result

| Designated file | Type | Indexed | Retrieved | SHA-256 match | Decoded | Browser rendering / playback | Time (ms) |
|---|---|---:|---:|---:|---:|---:|---:|
| REROUTER-USB-01-test-pattern | JPEG (existing control) | pass | pass | pass | pass | pass | 104.4 |
| REROUTER-USB-02-image-jpeg | JPEG 1024×768 | pass | pass | pass | pass | pass | 91.7 |
| REROUTER-USB-02-image-png | PNG 800×600 RGBA | pass | pass | pass | pass | pass | 69.7 |
| REROUTER-USB-02-video-h264 | MP4 H.264 / yuv420p, 3 s silent | pass | pass | pass | pass | pass | 98.3 |
| REROUTER-USB-02-video-vp9 | WebM VP9 / yuv420p, 3 s silent | pass | pass | pass | pass | pass | 98.7 |
| REROUTER-USB-02-audio-wav | WAV PCM S16LE, 2 s | pass | pass | pass | pass | pass | 100.8 |
| REROUTER-USB-02-audio-mp3 | MP3 96 kbps, 2 s | pass | pass | pass | pass | pass | 69.1 |
| REROUTER-USB-02-text | UTF-8 plain text, 324 bytes | pass | pass | pass | pass | pass | 37.5 |
| REROUTER-USB-02-document | one-page PDF, 3,090 bytes | pass | pass | pass | pass | pass | 49.2 |

The table above is one baseline pass from the local Media Lab after the reinsertion. Times are local HTTP request-to-complete measurements and are not a benchmark. The manifest records the expected sizes and SHA-256 values; every runtime hash matched.

## What was actually checked

- **Preparation and copy.** All eight USB-02 files were generated locally from code and had no personal metadata. They were copied to the root of the same exFAT USB drive that already held the USB-01 JPEG. The original file was preserved and copied files matched the manifest (8/8). No file was deleted; the drive was not formatted.
- **Windows ejection and reinsertion.** Windows Shell Eject put the drive into its normal **No Media** state (volume label and filesystem disappeared; the volume became inaccessible). The drive was physically moved back to the router. The DMS returned, its SSDP MediaServer advertisement returned, and a fresh Storage scan listed all nine allowlisted items without any router login. This is the automatic-indexing observation.
- **Retrieval and integrity.** Each item was fetched through its normal DMS resource. All nine returned the expected byte length and a matching SHA-256. Retrieval and integrity checks were repeated by a read-only Media Lab pass and by the stability monitor.
- **Decoding.** Pillow verified then reopened/loaded the two new images and the original image. PyMuPDF read the PDF; the WAV frame count was positive; the text decoded as UTF-8. The browser decoded the MP3, WAV, H.264 and VP9 media (loadedmetadata events with their expected durations).
- **Rendering and playback.** A real headless Chromium used the Media Lab players: both images loaded at their expected dimensions (1024×768 and 800×600), text was displayed, and both 2-second audio files and both 3-second silent videos played through to the ended event. For the PDF, a frame load was *not* accepted as proof: the Chrome PDF viewer frame reported the correct document title, and a 274×260 screenshot after scrolling it into view contained the four expected top-bar colours in left-to-right order (about 1,846 pixels each; x-positions 40, 89, 137 and 186). The app left PDF playback untested until this visible rendering was confirmed via its explicit button. Only then did the run reach 9 pass, 0 fail, 0 unsupported, 0 untested.
- **PDF evidence fixes.** The first browser pass exposed a CSP error: frame-ancestors 'none' blocked the same-origin PDF iframe, even though a load event made it look tested. The policy was corrected to frame-ancestors 'self' (it still rejects third-party framing) and the whole browser pass was rerun with zero console errors. A second review correctly noted that an iframe load event still does not prove the page was painted. The app now keeps PDF playback untested until an operator confirms a visible PDF page; the actual rendered screenshot was then pixel-checked as above. Regression assertions cover both the CSP and this load-event boundary.

## Limits

One JCO110 unit and revision, one exFAT USB drive, one client and one local network. No claim is made for other formats, drives, large libraries, write access or other firmware. The router admin **Unplug Drive** action was not exercised: after an idle Wi-Fi dropout, the dashboard reported no attached disk before the action could be taken. That control remains pending and is not implied by the Windows eject or by the reinsertion result. No router settings, shares or firmware were changed. No personal media was accessed.

## Stability

A short, low-frequency read-only check was run at 10-minute intervals after reinsertion: four cycles at 00:29:33, 00:39:34, 00:49:36 and 00:59:37 IST (about 30 minutes total). Each cycle re-ran the Storage scan and re-retrieved and SHA-256-checked every item. All four cycles passed with 9/9 items available, 9/9 hashes matching and the recorded decode/retrieval states passing (the soak re-decoded the server-decodable formats; browser decode/playback states were retained from the prior full browser pass); there were 36 item-observations, zero failures, zero retries and zero recovery attempts. Per-item minimum/maximum retrieval times across the four cycles are in [stability.md](stability.md).

This was deliberately stopped after four cycles rather than run all night. It is a short stability window, not an all-night or multi-hour reliability claim. Full browser checks were separate from the 10-minute cycles. The final browser pass left PDF playback untested until the actual rendered page was screenshot-verified and confirmed; afterward it reached 9/9 with zero console errors. The 10-minute cycles did not replay media.
