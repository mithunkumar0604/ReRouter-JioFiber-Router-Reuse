#!/usr/bin/env python3
"""ReRouter Media Lab - a local-only, read-only DLNA media compatibility bench."""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import ipaddress
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dlna import DlnaClient, DlnaError, discover_media_servers, fetch_device_description

HERE = Path(__file__).resolve().parent
APP_NAME = "ReRouter Media Lab"
APP_VERSION = "1.0.0"
ALLOW = json.loads((HERE / "allowlist.json").read_text(encoding="utf-8"))
ALLOW_ITEMS = ALLOW["items"]
BY_KEY = {item["key"]: item for item in ALLOW_ITEMS}
BY_TITLE = {item["title"].casefold(): item for item in ALLOW_ITEMS}
EXTENSIONS = (".jpg", ".jpeg", ".png", ".mp4", ".webm", ".wav", ".mp3", ".txt", ".pdf")
STATIC = {"app.js": "application/javascript; charset=utf-8", "styles.css": "text/css; charset=utf-8"}
ALLOWED_CHECKS = {"decode", "playback"}
ALLOWED_STATUS = {"pass", "fail", "unsupported", "untested"}
MAX_BODY = 65536


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def norm_title(title: str) -> str:
    t = re.sub(r"\s+", " ", (title or "").strip()).casefold()
    for ext in EXTENSIONS:
        if t.endswith(ext):
            return t[:-len(ext)].strip()
    return t


def local_ipv4() -> list[str]:
    import socket
    out = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            out.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in out if not ip.startswith("127.") and not ip.startswith("169.254."))


def is_local_ipv4(value: str) -> bool:
    try:
        ip = ipaddress.IPv4Address(value)
    except ValueError:
        return False
    return ip.is_private or ip.is_loopback


def new_task() -> dict:
    return {
        "current": "Idle — read-only local mode",
        "completed": ["Media Lab started on localhost only"],
        "next": "Discover the DLNA media server on the local Wi-Fi",
        "user_action_required": False,
        "user_action": "",
        "admin_login_required": False,
        "usb_move_required": False,
        "errors": [],
        "recovery": "None needed",
        "updated_at": utc_now(),
        "progress": {"done": 0, "total": 0, "percent": 0, "label": ""},
    }


class MediaLab:
    def __init__(self, source_ip: str | None = None, discovery_timeout: float = 8.0, description_url: str | None = None):
        self.lock = threading.RLock()
        self.source_ip = source_ip
        self.discovery_timeout = discovery_timeout
        self.description_url = description_url
        self.client: DlnaClient | None = None
        self.client_for: str | None = None
        self.description: dict | None = None
        self.discovered_count = 0
        self.found: dict[str, dict] = {}
        self.links: dict[str, str] = {}
        self.blobs: dict[str, tuple[bytes, str]] = {}
        self.hidden_count = 0
        self.scan_done = False
        self.task = new_task()
        self.history = []
        self.results = {it["key"]: self._fresh_result(it) for it in ALLOW_ITEMS}
        self.last_scan_at = None
        self.last_discovery_at = None
        self._log("Media Lab ready in local read-only mode")

    @staticmethod
    def _fresh_result(item: dict) -> dict:
        return {"key": item["key"], "title": item["title"], "label": item.get("label", item["title"]), "experiment": item.get("experiment", ""), "kind": item["kind"], "mime": item["mime"], "expected_bytes": item.get("bytes"), "expected_sha256": item.get("sha256"), "listed": "untested", "retrieval": "untested", "integrity": "untested", "decode": "untested", "playback": "untested", "transfer_ms": None, "transfer_mb_s": None, "received_bytes": None, "detail": "", "notes": []}

    def _log(self, text: str) -> None:
        print("[" + datetime.now().strftime("%H:%M:%S") + "] " + text, flush=True)

    def _touch(self) -> None:
        self.task["updated_at"] = utc_now()

    def _set_progress(self, done: int, total: int, label: str) -> None:
        with self.lock:
            total = max(0, int(total)); done = max(0, min(int(done), total))
            self.task["progress"] = {"done": done, "total": total, "percent": round(100 * done / total) if total else 0, "label": label}
            self._touch()

    def _set_current(self, current: str, next_operation: str | None = None) -> None:
        with self.lock:
            self.task["current"] = current
            if next_operation is not None:
                self.task["next"] = next_operation
            self._touch()
            self._log(current)

    def _finish(self, completed: str, next_operation: str | None = None) -> None:
        with self.lock:
            self.task["completed"].append(completed)
            if next_operation is not None:
                self.task["next"] = next_operation
            self.task["current"] = "Idle — read-only local mode"
            self._touch()

    def _error(self, message: str, recovery: str = "") -> None:
        with self.lock:
            self.task["errors"].append(message)
            self.task["current"] = "Stopped after an error"
            self.task["recovery"] = recovery or "Review the message, then use Refresh discovery or scan again."
            self._touch()
            self._log("ERROR: " + message)

    def verdict(self, r: dict) -> str:
        vals = [r["listed"], r["retrieval"], r["integrity"], r["decode"], r["playback"]]
        if "fail" in vals:
            return "fail"
        if "unsupported" in vals:
            return "unsupported"
        if all(v == "pass" for v in vals):
            return "pass"
        return "untested"

    def summary(self) -> dict:
        counts = {"pass": 0, "fail": 0, "unsupported": 0, "untested": 0, "total": len(self.results)}
        for r in self.results.values():
            counts[self.verdict(r)] += 1
        return counts

    def public_state(self) -> dict:
        with self.lock:
            res = []
            for r in self.results.values():
                out = copy.deepcopy(r)
                out["verdict"] = self.verdict(r)
                res.append(out)
            return {"app": {"name": APP_NAME, "version": APP_VERSION, "local_only": True}, "source_configured": bool(self.source_ip), "image_decoder_available": _has_image_decoder(), "discovery": {"status": "pass" if self.description else "untested", "at": self.last_discovery_at, "server_count": self.discovered_count, "friendly_name": self.description.get("friendly_name") if self.description else None, "device_type": self.description.get("device_type") if self.description else None}, "scan_at": self.last_scan_at, "listed_allowed": len(self.found), "hidden_non_allowlisted": self.hidden_count, "results": res, "summary": self.summary(), "task": copy.deepcopy(self.task), "history": copy.deepcopy(self.history[-20:])}

    def set_source(self, value: str | None) -> None:
        if value is None:
            return
        value = str(value).strip()
        if not is_local_ipv4(value):
            raise ValueError("source_ip must be a private local IPv4 address")
        if value not in local_ipv4() and value != self.source_ip:
            # local_ipv4() can be incomplete on some systems; allow a syntactically valid local address supplied by the operator.
            pass
        self.source_ip = value

    def discover(self) -> None:
        if not self.source_ip and not self.description_url:
            self._error("No local source address or MediaServer description URL configured", "Restart Media Lab with --source-ip <the computer local IPv4 address on the DMS network>, or with --description-url pointing at a MediaServer description already discovered on that LAN.")
            raise DlnaError("No local source address configured. Restart with --source-ip or --description-url.")
        if self.description_url:
            self._set_current("Fetching the configured read-only MediaServer description", "Scan the DMS Storage listing (designated synthetic titles only)")
            try:
                chosen = fetch_device_description(self.description_url)
                if not chosen.get("device_type", "").endswith("MediaServer:1"):
                    raise DlnaError("The configured description URL is not a MediaServer:1 device")
                self.discovered_count = 1
                self.description = chosen
                self.client_for = chosen["description_url"]
                self.client = DlnaClient(chosen["description_url"])
                self.last_discovery_at = utc_now()
                self.task["errors"] = []
                self.task["recovery"] = "None needed"
                self._finish("MediaServer description loaded (configured URL): " + chosen.get("friendly_name", "DMS"), "Scan the DMS Storage listing (designated synthetic titles only)")
                return
            except Exception as exc:
                self._error("DMS description load failed: " + str(exc), "Check the local media server is still advertising and the configured description URL is the one it advertises on the DMS LAN.")
                raise
        self._set_current("Discovering DLNA MediaServer via read-only SSDP on " + self.source_ip, "Fetch the MediaServer description and scan its Storage listing")
        try:
            found = discover_media_servers(self.source_ip, timeout=self.discovery_timeout)
            self.discovered_count = len(found)
            if not found:
                raise DlnaError("No MediaServer replied to SSDP. Check that the computer is on the DMS Wi-Fi and that --source-ip is that interface address. If SSDP is intermittent, pass its known description URL with --description-url instead.")
            chosen = None
            errs = []
            for candidate in found:
                try:
                    desc = fetch_device_description(candidate["location"])
                except DlnaError as exc:
                    errs.append(str(exc)); continue
                if desc.get("device_type", "").endswith("MediaServer:1"):
                    chosen = desc; break
            if chosen is None:
                raise DlnaError("SSDP replies did not provide a read-only MediaServer:1 ContentDirectory" + (" (" + "; ".join(errs[:2]) + ")" if errs else ""))
            self.description = chosen
            self.client_for = chosen["description_url"]
            self.client = DlnaClient(chosen["description_url"])
            self.last_discovery_at = utc_now()
            self.task["errors"] = []
            self.task["recovery"] = "None needed"
            self._finish("SSDP MediaServer discovery: " + chosen.get("friendly_name", "DMS"), "Scan the DMS Storage listing (designated synthetic titles only)")
        except Exception as exc:
            self._error("DMS discovery failed: " + str(exc), "Confirm the computer's Wi-Fi is on the JCO110 LAN, the USB drive is inserted, then retry discovery. If SSDP is intermittent, use --description-url with the DMS description URL advertised on that LAN.")
            raise

    def scan(self) -> None:
        """Scan once, with one automatic reconnection retry after a transient DMS error."""
        try:
            return self._scan_once()
        except DlnaError as exc:
            if not self.client_for or getattr(self, "_recovery_running", False):
                raise
            self._recovery_running = True
            try:
                self._set_current("DMS scan failed; automatically reconnecting to the saved MediaServer description", "Retry the DMS Storage listing once")
                self.client = DlnaClient(self.client_for)
                self.task["errors"] = []
                self.task["recovery"] = "Automatic reconnect succeeded; retrying the scan once."
                self.task["completed"].append("Automatic reconnect after a DMS scan error")
                self._set_progress(0, 1, "Recovery scan")
                self._scan_once()
                self.task["recovery"] = "Automatic reconnect succeeded; scan retry passed."
                self.history.append({"at": utc_now(), "kind": "auto-recovery", "summary": self.summary()})
                del self.history[:-30]
                return
            except Exception as exc2:
                self._error("DMS scan still failed after automatic reconnect: " + str(exc2), "Confirm the drive is inserted and the DMS is advertised, then retry. Do not remove an active drive.")
                raise
            finally:
                self._recovery_running = False

    def _scan_once(self) -> None:
        if self.client is None:
            raise DlnaError("No DMS discovered. Run discovery first.")
        self._set_current("Reading DMS ContentDirectory Storage subtree (read-only)", "Run retrieval, hash and decode checks")
        self._set_progress(0, 1, "Scanning DMS Storage listing")
        try:
            root = self.client.browse("0")
            storage = [e for e in root["entries"] if e.get("type") == "container" and e.get("title", "").strip().casefold() == "storage"]
            if not storage:
                raise DlnaError("The DMS has no Storage container; no other media containers were browsed.")
            queue = [(x["id"], 1) for x in storage]
            seen = set()
            found = {}
            hidden = 0
            allowed_seen = 0
            while queue:
                oid, depth = queue.pop(0)
                if oid in seen or depth > 3:
                    continue
                seen.add(oid)
                page = self.client.browse(oid)
                for e in page["entries"]:
                    if e.get("type") == "container":
                        queue.append((e["id"], depth + 1))
                    elif e.get("type") == "item":
                        item = BY_TITLE.get(norm_title(e.get("title", "")))
                        if item is None:
                            hidden += 1
                            continue
                        if item["key"] in found:
                            continue
                        found[item["key"]] = e
                        allowed_seen += 1
            self.found = found
            self.hidden_count = hidden
            self.links = {}
            self.blobs = {}
            self.last_scan_at = utc_now()
            self.scan_done = True
            for item in ALLOW_ITEMS:
                r = self.results[item["key"]]
                if item["key"] in found:
                    r["listed"] = "pass"
                    self.links[item["key"]] = _pick_resource(found[item["key"]], item)
                    r["detail"] = "Listed by DMS ContentDirectory"
                else:
                    r["listed"] = "untested"
                    r["detail"] = "Not observed in the last Storage listing (may be absent, not indexed yet, or removed)"
            self._set_progress(1, 1, "DMS Storage listing complete")
            self.task["errors"] = []
            self.task["recovery"] = "None needed"
            self._finish("Storage listing scanned: " + str(allowed_seen) + " designated synthetic item(s) listed; " + str(hidden) + " other item(s) hidden", "Run retrieval checks for listed items")
        except Exception as exc:
            self._error("DMS storage scan failed: " + str(exc), "Try Refresh listing. If the DMS is unavailable, confirm the drive is inserted; do not remove it while active.")
            raise

    def get_link(self, key: str) -> str:
        if key not in BY_KEY:
            raise KeyError(key)
        link = self.links.get(key)
        if not link:
            raise DlnaError("This designated item is not in the last Storage listing.")
        return link

    def fetch_blob(self, key: str, check: bool = False) -> tuple[bytes, str]:
        item = BY_KEY[key]
        url = self.get_link(key)
        t0 = time.perf_counter()
        req = urllib.request.Request(url, headers={"User-Agent": "ReRouter-Media-Lab/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                b = resp.read()
                ctype = resp.headers.get("Content-Type", item["mime"])
                status = resp.status
        except Exception as exc:
            r = self.results[key]
            r["retrieval"] = "fail"
            r["notes"].append("Retrieval error: " + str(exc)[:150])
            if check:
                self.task["errors"].append("Retrieval failed for " + item["title"] + ": " + str(exc)[:200])
            raise DlnaError("Retrieval failed for " + item["title"] + ": " + str(exc)) from exc
        ms = max(0.001, (time.perf_counter() - t0) * 1000.0)
        r = self.results[key]
        sha = hashlib.sha256(b).hexdigest()
        r["retrieval"] = "pass" if status == 200 and len(b) > 0 else "fail"
        r["received_bytes"] = len(b)
        r["transfer_ms"] = round(ms, 2)
        r["transfer_mb_s"] = round((len(b) / 1048576.0) / (ms / 1000.0), 3) if ms else None
        r["integrity"] = "pass" if sha == item.get("sha256") else "fail"
        if r["integrity"] != "pass":
            r["notes"].append("SHA-256 did not match the expected synthetic fixture hash")
        if r["retrieval"] == "pass":
            r["detail"] = "HTTP " + str(status) + "; " + str(len(b)) + " bytes in " + str(round(ms, 1)) + " ms"
        self.blobs[key] = (b, ctype)
        return b, ctype

    def decode_available(self, key: str, blob: bytes) -> bool:
        r = self.results[key]; item = BY_KEY[key]; kind = item["kind"]
        try:
            if kind == "image":
                if not _has_image_decoder():
                    r["decode"] = "untested"; return False
                from PIL import Image
                # Pillow requires verify() before load(); a verified file must be
                # reopened before decode. Do both on fresh handles.
                with Image.open(io.BytesIO(blob)) as verifier:
                    verifier.verify()
                with Image.open(io.BytesIO(blob)) as decoded:
                    decoded.load()
                    size = decoded.size
                    fmt = decoded.format
                r["decode"] = "pass"
                r["notes"].append("server Pillow verify then decode: " + str(fmt) + " " + str(size))
                return True
            if kind == "text":
                blob.decode("utf-8"); r["decode"] = "pass"; return True
            if kind == "pdf":
                try:
                    import pymupdf
                    doc = pymupdf.open(stream=blob, filetype="pdf")
                except ImportError:
                    try:
                        import fitz
                        doc = fitz.open(stream=blob, filetype="pdf")
                    except ImportError:
                        r["decode"] = "untested"; return False
                pages = doc.page_count; doc.close(); r["decode"] = "pass" if pages > 0 else "fail"; return pages > 0
            if kind == "audio" and item["mime"] == "audio/wav":
                with wave.open(io.BytesIO(blob), "rb") as w:
                    n = w.getnframes(); r["decode"] = "pass" if n > 0 else "fail"
                return n > 0
            # MP3 and video need an actual media player/browser decoder.
            r["decode"] = "untested" if r["decode"] == "untested" else r["decode"]
            return False
        except Exception as exc:
            r["decode"] = "fail"; r["notes"].append("Decode error: " + str(exc)[:150]); return False

    def check_listed(self, keys: list[str] | None = None) -> None:
        if self.client is None:
            raise DlnaError("No DMS discovered. Run discovery first.")
        if keys:
            # History counters belong to this selection, not to every known fixture.
            keys = list(dict.fromkeys(k for k in keys if k in BY_KEY))
        else:
            keys = [it["key"] for it in ALLOW_ITEMS if self.results[it["key"]]["listed"] == "pass"]
        if not keys:
            raise DlnaError("No designated item is listed. Scan the DMS Storage listing first.")
        started = time.monotonic()
        try:
            self._set_progress(0, len(keys), "Retrieval + integrity checks")
            for i, key in enumerate(keys, 1):
                if key not in BY_KEY:
                    continue
                self._set_current("Retrieving + hashing " + str(i) + "/" + str(len(keys)) + ": " + BY_KEY[key]["title"], "Decode where a local decoder is available; then browser/player checks")
                try:
                    blob, ctype = self.fetch_blob(key, check=True)
                    self.decode_available(key, blob)
                except DlnaError:
                    self._set_progress(i, len(keys), "Retrieval + integrity checks")
                    continue
                self._set_progress(i, len(keys), "Retrieval + integrity checks")
            selected_results = [self.results[k] for k in keys]
            self.history.append({"at": utc_now(), "kind": "retrieve+verify", "items": len(keys), "selection": list(keys), "retrieval_pass": sum(1 for r in selected_results if r["retrieval"] == "pass"), "integrity_pass": sum(1 for r in selected_results if r["integrity"] == "pass"), "decode_pass": sum(1 for r in selected_results if r["decode"] == "pass"), "playback_pass": sum(1 for r in selected_results if r["playback"] == "pass"), "elapsed_ms": round((time.monotonic() - started) * 1000, 1)})
            del self.history[:-30]
            self.task["errors"] = []
            self.task["recovery"] = "None needed"
            self._finish("Retrieval/hash checks attempted for " + str(len(keys)) + " listed item(s)", "Run player checks in the browser")
        except Exception as exc:
            self._error("Retrieval check aborted: " + str(exc), "Use Refresh listing or retry the check. Missing files stay marked untested.")
            raise

    def observe(self, key: str, check: str, status: str, detail: str = "") -> None:
        if key not in BY_KEY:
            raise KeyError(key)
        if check not in ALLOWED_CHECKS:
            raise ValueError("check must be decode or playback")
        if status not in ALLOWED_STATUS:
            raise ValueError("status must be pass, fail, unsupported or untested")
        with self.lock:
            r = self.results[key]
            r[check] = status
            if detail:
                r["notes"].append((check + ": " + detail)[:300])
            done = sum(1 for x in self.results.values() if x["playback"] != "untested")
            self._set_progress(done, len(self.results), "Browser observations")
            self._finish("Browser observation: " + BY_KEY[key]["title"] + " " + check + " = " + status, "Continue player checks for other designated items")

    def report_dict(self) -> dict:
        with self.lock:
            files = []
            for item in ALLOW_ITEMS:
                r = self.results[item["key"]]
                files.append({"key": item["key"], "title": item["title"], "experiment": item.get("experiment", ""), "kind": item["kind"], "mime": item["mime"], "expected_bytes": item.get("bytes"), "expected_sha256": item.get("sha256"), "listed": r["listed"], "retrieval": r["retrieval"], "integrity": r["integrity"], "decode": r["decode"], "playback": r["playback"], "transfer_ms": r["transfer_ms"], "transfer_mb_s": r["transfer_mb_s"], "received_bytes": r["received_bytes"], "verdict": self.verdict(r)})
            return {"schema": "rerouter.media_lab.report.v1", "app": {"name": APP_NAME, "version": APP_VERSION}, "generated_at": utc_now(), "scope": "Read-only local DLNA media compatibility bench for designated synthetic USB test files", "server": {"device_type": self.description.get("device_type") if self.description else None, "content_directory": bool(self.description)}, "privacy": {"description": "This report excludes device friendly names, network names, IP/MAC addresses, device serial numbers, hostnames, local paths, credentials, raw logs and screenshots.", "allowlist_only": True}, "summary": self.summary(), "files": files, "limits": ["One JCO110 and one local client; no general compatibility claim.", "Times are local HTTP transfer measurements, not storage benchmarks.", "Player results are client-side observations set only after browser playback events.", "Unsupported means a decoder/player did not accept the file; untested means no observation yet."], "task": {"errors_count": len(self.task["errors"]), "recovery_offered": bool(self.task["errors"])}}

    def report_markdown(self) -> str:
        d = self.report_dict(); s = d["summary"]
        lines = ["# ReRouter Media Lab report", "", "**Generated (UTC):** " + d["generated_at"], "**Scope:** " + d["scope"], "", "Summary: " + str(s["pass"]) + " pass · " + str(s["fail"]) + " fail · " + str(s["unsupported"]) + " unsupported · " + str(s["untested"]) + " untested", "", "| File | Kind | Listed | Retrieved | Integrity | Decode | Playback | Transfer ms | Verdict |", "|---|---|---|---|---|---|---|---:|---|"]
        for f in d["files"]:
            lines.append("| " + f["title"] + " | " + f["kind"] + " | " + f["listed"] + " | " + f["retrieval"] + " | " + f["integrity"] + " | " + f["decode"] + " | " + f["playback"] + " | " + ("—" if f["transfer_ms"] is None else str(f["transfer_ms"])) + " | " + f["verdict"] + " |")
        lines += ["", "Privacy: " + d["privacy"]["description"], "", "Limits:"] + ["- " + x for x in d["limits"]]
        return "\n".join(lines) + "\n"


def _has_image_decoder() -> bool:
    try:
        import PIL  # noqa: F401
        return True
    except Exception:
        return False


def _pick_resource(entry: dict, item: dict) -> str:
    res = [r for r in entry.get("resources", []) if r.get("url")]
    if not res:
        raise DlnaError("The listed item has no resource URL: " + item["title"])
    for r in res:
        if r.get("size") == item.get("bytes"):
            return r["url"]
    for r in res:
        if ",," not in r.get("protocol_info", "") and "JPEG_TN" not in r.get("protocol_info", ""):
            return r["url"]
    return res[0]["url"]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "ReRouterMediaLab/1.0"

    @property
    def lab(self) -> MediaLab:
        return self.server.lab  # type: ignore[attr-defined]

    def log_message(self, fmt, *args):
        # Keep terminal status concise and do not print IP addresses.
        print("http", args[1] if len(args) > 1 else "", flush=True)

    def _headers(self, status: int, ctype: str, length: int | None = None, extra: dict | None = None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        if length is not None:
            self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; media-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def _json(self, status: int, value: dict):
        b = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self._headers(status, "application/json; charset=utf-8", len(b)); self.wfile.write(b)

    def _problem(self, status: int, code: str, message: str):
        self._json(status, {"ok": False, "error": code, "message": message})

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        return host in ("127.0.0.1", "localhost")

    def _post_ok(self):
        if self.headers.get("X-ReRouter-Media-Lab") != "1":
            raise PermissionError("Missing same-origin lab header")
        origin = self.headers.get("Origin")
        if origin:
            host = self.headers.get("Host", "")
            if origin != "http://" + host:
                raise PermissionError("Foreign Origin rejected")

    def _read_json(self) -> dict:
        try: n = int(self.headers.get("Content-Length") or "0")
        except ValueError: n = 0
        if n > MAX_BODY: raise ValueError("Request body too large")
        raw = self.rfile.read(n) if n else b"{}"
        try: value = json.loads(raw.decode("utf-8") or "{}")
        except Exception: raise ValueError("Request body is not valid JSON")
        if not isinstance(value, dict): raise ValueError("Request body must be a JSON object")
        return value

    def do_GET(self):
        try:
            parsed = urllib.parse.urlsplit(self.path); path = parsed.path; qs = urllib.parse.parse_qs(parsed.query)
            if not self._host_ok():
                return self._problem(403, "invalid_host", "Only localhost Host values are accepted")
            if path == "/":
                b = (HERE / "static" / "index.html").read_bytes(); self._headers(200, "text/html; charset=utf-8", len(b)); self.wfile.write(b); return
            if path.startswith("/static/") and path.count("/") == 2:
                name = path[len("/static/"):]
                if name in STATIC:
                    b = (HERE / "static" / name).read_bytes(); self._headers(200, STATIC[name], len(b)); self.wfile.write(b); return
            if path == "/api/health":
                return self._json(200, {"ok": True, "name": APP_NAME, "version": APP_VERSION, "local_only": True})
            if path == "/api/state":
                return self._json(200, self.lab.public_state())
            if path == "/api/report":
                fmt = (qs.get("format") or ["json"])[0].lower()
                if fmt == "md": body = self.lab.report_markdown().encode("utf-8"); ctype = "text/markdown; charset=utf-8"; ext = "md"
                elif fmt == "json": body = json.dumps(self.lab.report_dict(), ensure_ascii=False, indent=2).encode("utf-8") + b"\n"; ctype = "application/json; charset=utf-8"; ext = "json"
                else: return self._problem(400, "invalid_format", "format must be json or md")
                extra = {"Content-Disposition": 'attachment; filename="rerouter-media-lab-report.' + ext + '"'} if qs.get("download") else {}
                return self._headers(200, ctype, len(body), extra) or self.wfile.write(body)
            if path.startswith("/api/media/"):
                key = urllib.parse.unquote(path[len("/api/media/"):])
                return self._send_media(key)
            return self._problem(404, "not_found", "Not found")
        except Exception as exc:
            self._problem(500, "internal_error", "Unexpected Media Lab error: " + str(exc)[:200])

    def _send_media(self, key: str):
        if key not in BY_KEY:
            return self._problem(404, "not_allowlisted", "Only designated synthetic test media is served")
        try:
            blob, ctype = self.lab.blobs.get(key) or self.lab.fetch_blob(key, check=False)
        except DlnaError as exc:
            return self._problem(409, "not_available", str(exc))
        # Small synthetic fixtures only: full-in-memory byte-range service.
        start, end = 0, len(blob) - 1; status = 200
        rng = self.headers.get("Range")
        if rng and rng.startswith("bytes="):
            try:
                a, b = rng[6:].split("-", 1)
                if a and not b: start = int(a); end = len(blob) - 1
                elif not a and b: start = max(0, len(blob) - int(b)); end = len(blob) - 1
                else: start = int(a); end = int(b)
                end = min(end, len(blob) - 1); start = max(0, start)
                if start > end: raise ValueError
                status = 206
            except Exception:
                return self._problem(416, "bad_range", "Invalid Range header")
        part = blob[start:end + 1]
        extra = {"Accept-Ranges": "bytes", "Content-Disposition": 'inline; filename="' + BY_KEY[key]["title"] + '"'}
        if status == 206: extra["Content-Range"] = "bytes " + str(start) + "-" + str(end) + "/" + str(len(blob))
        self._headers(status, ctype, len(part), extra); self.wfile.write(part)

    def do_POST(self):
        try:
            if not self._host_ok():
                return self._problem(403, "invalid_host", "Only localhost Host values are accepted")
            self._post_ok()
            path = urllib.parse.urlsplit(self.path).path
            if path == "/api/discover":
                payload = self._read_json()
                if "source_ip" in payload: self.lab.set_source(str(payload["source_ip"]))
                self.lab.discover(); return self._json(200, {"ok": True, "state": self.lab.public_state()})
            if path == "/api/scan":
                self._read_json(); self.lab.scan(); return self._json(200, {"ok": True, "state": self.lab.public_state()})
            if path == "/api/check":
                payload = self._read_json(); keys = payload.get("keys") or None
                if keys is not None and (not isinstance(keys, list) or any(not isinstance(k, str) for k in keys)): return self._problem(400, "bad_keys", "keys must be an array of strings")
                self.lab.check_listed(keys); return self._json(200, {"ok": True, "state": self.lab.public_state()})
            if path == "/api/observe":
                payload = self._read_json(); key = str(payload.get("key", "")); check = str(payload.get("check", "")); status = str(payload.get("status", "")); detail = str(payload.get("detail", ""))[:300]
                if key not in BY_KEY: return self._problem(404, "not_allowlisted", "Unknown designated item")
                self.lab.observe(key, check, status, detail); return self._json(200, {"ok": True, "state": self.lab.public_state()})
            return self._problem(404, "not_found", "Not found")
        except PermissionError as exc:
            self._problem(403, "forbidden", str(exc))
        except (DlnaError, ValueError) as exc:
            self._problem(409, "operation_failed", str(exc))
        except Exception as exc:
            self._problem(500, "internal_error", "Unexpected Media Lab error: " + str(exc)[:200])

    def do_HEAD(self):
        # small API convenience; not needed for main use
        if urllib.parse.urlsplit(self.path).path == "/api/health": return self._json(200, {"ok": True})
        self._problem(405, "method_not_allowed", "Use GET")


class LabHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_server(lab: MediaLab, port: int = 8788, host: str = "127.0.0.1") -> LabHTTPServer:
    if host != "127.0.0.1": raise ValueError("Media Lab binds only to 127.0.0.1")
    srv = LabHTTPServer((host, port), Handler); srv.lab = lab; return srv


def main() -> None:
    ap = argparse.ArgumentParser(description="ReRouter Media Lab — local read-only DLNA media compatibility bench")
    ap.add_argument("--port", type=int, default=8788)
    ap.add_argument("--discovery-timeout", type=float, default=8.0, help="Seconds to wait for a standard SSDP MediaServer reply (default 8)")
    ap.add_argument("--source-ip", default=None, help="Local IPv4 address of the Wi-Fi interface on the DMS LAN (required for reliable SSDP on a multi-interface host)")
    ap.add_argument("--description-url", default=None, help="Optional read-only DMS device-description URL already advertised on that LAN; alternative when SSDP replies are intermittent")
    args = ap.parse_args()
    lab = MediaLab(args.source_ip, discovery_timeout=args.discovery_timeout, description_url=args.description_url)
    srv = make_server(lab, args.port)
    print(APP_NAME + " " + APP_VERSION + " — http://127.0.0.1:" + str(args.port) + "/")
    print("Local-only, read-only. No router configuration or Internet dependency. Ctrl+C to stop.")
    try: srv.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt: pass
    finally: srv.server_close()


if __name__ == "__main__":
    main()
