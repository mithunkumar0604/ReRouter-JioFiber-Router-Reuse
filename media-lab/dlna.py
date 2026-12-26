"""Minimal read-only UPnP/DLNA MediaServer discovery and ContentDirectory client.

Standard library only. No authentication, mutation, uploads or device configuration.
"""
from __future__ import annotations

import socket
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

USER_AGENT = "ReRouter-Media-Lab/1.0 (read-only local DLNA client)"
DEFAULT_TIMEOUT = 20.0
SSDP_ADDR = ("239.255.255.250", 1900)


class DlnaError(RuntimeError):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _txt(parent, name: str, default: str = "") -> str:
    el = parent.find(name)
    if el is None:
        for e in parent:
            if _local(e.tag) == name:
                return (e.text or "").strip()
        return default
    return (el.text or "").strip()


def discover_media_servers(source_ip: str | None = None, timeout: float = 3.0) -> list[dict]:
    """Send one M-SEARCH and collect MediaServer descriptions from the LAN."""
    msg = ("M-SEARCH * HTTP/1.1\r\n"
           "HOST: 239.255.255.250:1900\r\n"
           "MAN: \"ssdp:discover\"\r\n"
           "MX: 1\r\n"
           "ST: urn:schemas-upnp-org:device:MediaServer:1\r\n"
           "USER-AGENT: " + USER_AGENT + "\r\n\r\n").encode("utf-8")
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    found: dict[str, dict] = {}
    try:
        sock.settimeout(0.4)
        if source_ip:
            sock.bind((source_ip, 0))
        try:
            sock.sendto(msg, SSDP_ADDR)
        except OSError as exc:
            raise DlnaError("SSDP send failed: " + str(exc)) from exc
        deadline = time.monotonic() + max(0.5, timeout)
        while time.monotonic() < deadline:
            try:
                data, addr = sock.recvfrom(8192)
            except socket.timeout:
                continue
            text = data.decode("utf-8", "replace")
            lines = text.replace("\r\n", "\n").split("\n")
            if not lines or not lines[0].upper().startswith("HTTP/"):
                continue
            hdr = {}
            for line in lines[1:]:
                if ":" in line:
                    k, v = line.split(":", 1)
                    hdr[k.strip().lower()] = v.strip()
            location = hdr.get("location", "")
            if not location:
                continue
            if not (location.lower().startswith("http://") or location.lower().startswith("https://")):
                continue
            if location not in found:
                found[location] = {"location": location, "st": hdr.get("st", ""), "usn": hdr.get("usn", ""), "address": addr[0]}
    finally:
        sock.close()
    return list(found.values())


def parse_device_description(data: bytes, location: str) -> dict:
    """Return only the MediaServer fields needed by this read-only client."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise DlnaError("Device description is not valid XML") from exc
    device = next((e for e in root.iter() if _local(e.tag) == "device"), None)
    if device is None:
        raise DlnaError("Device description has no device element")
    services = []
    for svc in device.iter():
        if _local(svc.tag) != "service":
            continue
        stype = _txt(svc, "serviceType")
        curl = _txt(svc, "controlURL")
        if stype and curl:
            services.append({"service_type": stype, "service_id": _txt(svc, "serviceId"), "control_url": urllib.parse.urljoin(location, curl), "event_sub_url": urllib.parse.urljoin(location, _txt(svc, "eventSubURL")) if _txt(svc, "eventSubURL") else "", "scpd_url": urllib.parse.urljoin(location, _txt(svc, "SCPDURL")) if _txt(svc, "SCPDURL") else ""})
    cd = next((s for s in services if s["service_type"].endswith(":service:ContentDirectory:1")), None)
    if cd is None:
        raise DlnaError("Device description has no ContentDirectory:1 service")
    return {
        "description_url": location,
        "friendly_name": _txt(device, "friendlyName") or "Unnamed DLNA MediaServer",
        "manufacturer": _txt(device, "manufacturer"),
        "model_name": _txt(device, "modelName"),
        "device_type": _txt(device, "deviceType"),
        "services": services,
        "content_directory_url": cd["control_url"],
        "content_directory_scpd": cd["scpd_url"],
    }


def build_browse_envelope(object_id: str = "0", start: int = 0, count: int = 500) -> bytes:
    oid = escape(str(object_id), {'"': "&quot;"})
    body = ("<?xml version=\"1.0\" encoding=\"utf-8\"?>"
            "<s:Envelope xmlns:s=\"http://schemas.xmlsoap.org/soap/envelope/\" s:encodingStyle=\"http://schemas.xmlsoap.org/soap/encoding/\">"
            "<s:Body><u:Browse xmlns:u=\"urn:schemas-upnp-org:service:ContentDirectory:1\">"
            "<ObjectID>" + oid + "</ObjectID><BrowseFlag>BrowseDirectChildren</BrowseFlag>"
            "<Filter>*</Filter><StartingIndex>" + str(max(0, int(start))) + "</StartingIndex>"
            "<RequestedCount>" + str(max(1, int(count))) + "</RequestedCount>"
            "<SortCriteria></SortCriteria></u:Browse></s:Body></s:Envelope>")
    return body.encode("utf-8")


def parse_browse_response(data: bytes) -> dict:
    """Parse a ContentDirectory Browse SOAP response into plain entry dictionaries."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise DlnaError("Browse response is not valid XML") from exc
    values = {}
    for e in root.iter():
        n = _local(e.tag)
        if n in ("Result", "TotalMatches", "NumberReturned"):
            values[n] = e.text or ""
    if "Result" not in values:
        # SOAP Fault has Faultstring / faultcode
        msg = next((e.text for e in root.iter() if _local(e.tag) in ("Text", "faultstring") and e.text), "SOAP Browse failed")
        raise DlnaError("DMS Browse error: " + str(msg).strip())
    try:
        didl = ET.fromstring(values["Result"])
    except ET.ParseError as exc:
        raise DlnaError("DIDL-Lite result is invalid XML") from exc
    entries = []
    for e in didl:
        tag = _local(e.tag)
        if tag not in ("item", "container"):
            continue
        rec = {"type": tag, "id": e.get("id", ""), "parent_id": e.get("parentID", ""), "child_count": e.get("childCount"), "title": _txt(e, "title"), "upnp_class": _txt(e, "class"), "resources": []}
        for child in e:
            if _local(child.tag) == "res":
                try: sz = int(child.get("size")) if child.get("size") is not None else None
                except ValueError: sz = None
                rec["resources"].append({"url": (child.text or "").strip(), "protocol_info": child.get("protocolInfo", ""), "size": sz, "resolution": child.get("resolution", ""), "duration": child.get("duration", "")})
        entries.append(rec)
    return {"total_matches": int(values.get("TotalMatches") or len(entries)), "number_returned": int(values.get("NumberReturned") or len(entries)), "entries": entries}


class DlnaClient:
    def __init__(self, description_url: str, timeout: float = DEFAULT_TIMEOUT):
        self.timeout = timeout
        self.description_url = description_url
        self.description = fetch_device_description(description_url, timeout)
        self.content_directory_url = self.description["content_directory_url"]

    def browse(self, object_id: str = "0", start: int = 0, count: int = 500) -> dict:
        data = build_browse_envelope(object_id, start, count)
        req = urllib.request.Request(self.content_directory_url, data=data, method="POST", headers={"Content-Type": "text/xml; charset=\"utf-8\"", "SOAPACTION": "\"urn:schemas-upnp-org:service:ContentDirectory:1#Browse\"", "User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return parse_browse_response(r.read())
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:500]
            raise DlnaError("DMS Browse returned HTTP " + str(exc.code), exc.code) from exc
        except urllib.error.URLError as exc:
            raise DlnaError("DMS Browse failed: " + str(exc.reason)) from exc


def fetch_device_description(location: str, timeout: float = DEFAULT_TIMEOUT) -> dict:
    req = urllib.request.Request(location, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            if r.status != 200:
                raise DlnaError("Device description returned HTTP " + str(r.status), r.status)
            return parse_device_description(r.read(), r.geturl() or location)
    except urllib.error.HTTPError as exc:
        raise DlnaError("Device description returned HTTP " + str(exc.code), exc.code) from exc
    except urllib.error.URLError as exc:
        raise DlnaError("Device description unavailable: " + str(exc.reason)) from exc
