# USB-02 · short low-frequency stability window

**Dates:** 00:29:33–00:59:37 IST, 27 December 2026 (19:29:33–19:59:37 UTC, 26 December).
**Unit:** JCO110 rev 01, stock R1.136.
**Mode:** read-only DLNA; no login, no router settings, no physical change during the window.

The monitor ran four cycles at 10-minute intervals: Storage scan, retrieval, SHA-256 and server-side decode for the server-decodable formats. Its own new checks did not re-decode MP3/MP4/WebM; those decode states and playback observations were retained from the prior full browser pass. It did not repeat GUI/browser playback in every cycle.

| Cycle | Time (UTC) | Listed | Retrieval | Integrity | Decode recorded | State summary |
|---:|---|---:|---:|---:|---:|---|
| 0 | 19:29:33 | 9/9 | 9/9 | 9/9 | 9/9 | 9 pass, 0 fail, 0 unsupported, 0 untested |
| 1 | 19:39:34 | 9/9 | 9/9 | 9/9 | 9/9 | 9 pass, 0 fail, 0 unsupported, 0 untested |
| 2 | 19:49:36 | 9/9 | 9/9 | 9/9 | 9/9 | 9 pass, 0 fail, 0 unsupported, 0 untested |
| 3 | 19:59:37 | 9/9 | 9/9 | 9/9 | 9/9 | 9 pass, 0 fail, 0 unsupported, 0 untested |

**Totals:** 4 cycles, 36 item-observations, 0 failed observations, 0 automatic retries/recoveries needed. Every cycle's first attempt passed. The State summary column includes retained browser playback observations.

| File | Min ms | Avg ms | Max ms |
|---|---:|---:|---:|
| REROUTER-USB-01-test-pattern | 98.78 | 151.0 | 235.36 |
| REROUTER-USB-02-image-jpeg | 91.7 | 145.1 | 203.09 |
| REROUTER-USB-02-image-png | 69.68 | 119.7 | 164.96 |
| REROUTER-USB-02-video-h264 | 98.3 | 160.1 | 222.0 |
| REROUTER-USB-02-video-vp9 | 98.69 | 159.8 | 260.99 |
| REROUTER-USB-02-audio-wav | 95.37 | 127.5 | 161.1 |
| REROUTER-USB-02-audio-mp3 | 51.19 | 79.3 | 117.62 |
| REROUTER-USB-02-text | 37.45 | 61.1 | 85.24 |
| REROUTER-USB-02-document | 49.15 | 86.8 | 152.42 |

Latency varies with ordinary local Wi-Fi/OS scheduling and is not a benchmark. The window is ~30 minutes; it is not an overnight reliability claim. Full browser checks were separate from the 10-minute cycles. The final stricter pass required screenshot-verified visible rendering plus explicit confirmation for the PDF; it reached 9/9 with zero console errors. The monitor was stopped after four cycles to avoid an expensive hours-long soak.

Source: local usb02-stability-20261227.jsonl (not published; no raw logs or network identifiers).
