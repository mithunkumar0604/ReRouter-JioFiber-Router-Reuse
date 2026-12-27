# ReRouter Media Lab

A **localhost-only, read-only** companion for the JCO110 USB media tests. It uses the ordinary DLNA/UPnP MediaServer that the Jio device advertises on the local network. It never signs in to the router, never changes router settings, has no accounts, no cloud calls and no runtime Internet requirement.

## Start

From the repository root, with the computer on the **same local Wi-Fi as the DMS**:

    python media-lab/server.py --port 8788 --source-ip <local IPv4 address on that Wi-Fi>

Open http://127.0.0.1:8788/ . Use `--source-ip` on hosts with more than one interface (for example, phone USB Internet next to Jio Wi-Fi): SSDP must use the local address on the DMS network. SSDP replies can be intermittent; the lab waits 8 s by default. If it still receives no reply, an already discovered normal DMS description URL can be supplied read-only, for example `--description-url http://<DMS-address>:2869/dms_descr.xml`. That is the same description URL SSDP advertises, not a different or privileged interface. Never add router credentials. The server binds only to 127.0.0.1. Python 3.10+; no package install is required for discovery, listing, retrieval, the UI or reports. If Pillow or PyMuPDF is already installed, the server also performs local image/PDF decode checks; the browser remains the actual HTML player.

## The guided workflow

1. **Discover DMS** — one read-only SSDP M-SEARCH on `--source-ip`, then fetch the MediaServer description and its ContentDirectory service.
2. **Scan Storage listing** — reads only the DMS `Storage` subtree. Only titles in `allowlist.json` (exact synthetic fixture titles) become entries. Other DMS titles are counted and discarded; they are never displayed, stored in results, or proxied.
3. **Retrieve & check integrity** — fetch each listed synthetic item through its normal DMS resource URL, measure local duration, compare the SHA-256 with the fixture manifest and, when a decoder is installed, decode it locally.
4. **Test browser previews** — image previews load in the page; audio/video elements get metadata and playback events, text is shown in a pre element and PDFs attempt an in-page document view. Only after actual DOM events does the browser report decode/playback status.

The PDF preview is not marked played just because its iframe loaded: an operator must confirm that the PDF viewer page is visibly rendered (the automated validation also pixel-checked the rendered page). The **task status panel** is always visible. It shows the current operation, completed operations, the next operation, whether user action is required, whether router admin login is required (this app's path: no), whether USB movement is required, errors and recovery. Terminal output also prints a short progress line for every operation. An operation progress bar shows completed / total items and a percent; the recent retrieval-pass list records the last few checks and the recovery result. After a transient DMS scan error the server makes one automatic reconnect to its saved MediaServer description and retries the scan once; the attempt and result stay in the recovery field. It does not retry in a loop, and no automatic events modify router configuration. Its state is read-only JSON from `/api/state`.

## Status vocabulary

- **untested** — no observation yet (not a failure).
- **pass** — the specific check completed successfully.
- **fail** — a check was attempted and failed (for example a SHA-256 mismatch or decode error).
- **unsupported** — a browser decoder/player did not accept the file. This is kept separate from failed storage.

A listing alone is not decode or playback. Transfer time is local HTTP elapsed time, not a storage benchmark. No claim is made for devices, firmware, codecs or files outside this lab.

## Privacy and security

- Binds **127.0.0.1 only**; requires the local Host and an `X-ReRouter-Media-Lab: 1` request header on POST; rejects foreign Origin. Content-Security-Policy rejects external resources.
- Display and download are restricted to the explicit allowlist; unknown DMS titles are never returned. The media proxy fetches only an allowed item's chosen resource URL.
- The privacy-safe Markdown/JSON report (Download links) excludes addresses, hostnames, device friendly names, network names, MACs, serial numbers, local paths, credentials, raw logs and screenshots. No cookies, telemetry, analytics, CDN or cloud API is used.
- Safe USB removal, deletion, format and settings are outside this app. Do not unplug an actively mounted drive. Use the router's normal Safely Remove control with a person present.

## Files

- `server.py` — stdlib HTTP server, media allowlist state, retrieval checks, task state, report export.
- `dlna.py` — stdlib SSDP discovery and read-only ContentDirectory SOAP client.
- `allowlist.json` — explicit synthetic titles, expected sizes and SHA-256 hashes.
- `static/` — dependency-free HTML, CSS and JS interface.
- `tests/test_media_lab.py` — 19 offline HTTP/unit tests (XML parsing, allowlist filtering, privacy reports, verdicts, local-host checks).

## Test

    python -B -m unittest discover -s tests -t . -v

The tests use synthetic XML fixtures only and do not contact the router or the Internet.

## Limits

This is not a general media browser or a file manager. It has no write/delete/upload capability and does not administer the router. Discoverability and playback depend on the Jio DMS currently advertising on the local LAN. If no DMS is visible, the app reports that and leaves all items untested; it does not fall back to any other source.
