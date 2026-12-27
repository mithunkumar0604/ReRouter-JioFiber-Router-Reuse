import io
import json
import sys
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import dlna
import server as labserver

DESC = b'''<root xmlns="urn:schemas-upnp-org:device-1-0"><device><deviceType>urn:schemas-upnp-org:device:MediaServer:1</deviceType><friendlyName>Synthetic DMS</friendlyName><manufacturer>Synthetic</manufacturer><modelName>TestModel</modelName><serviceList><service><serviceType>urn:schemas-upnp-org:service:ContentDirectory:1</serviceType><serviceId>urn:upnp-org:serviceId:ContentDirectory</serviceId><controlURL>/ContentDirectory/control</controlURL><SCPDURL>/dms_cds.xml</SCPDURL></service></serviceList></device></root>'''

DIDL = '''<DIDL-Lite xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/"><container id="v1" parentID="Storage" childCount="1"><dc:title>Synthetic volume</dc:title><upnp:class>object.container</upnp:class></container><item id="i1" parentID="v1"><dc:title>REROUTER-USB-02-image-jpeg</dc:title><upnp:class>object.item.imageItem</upnp:class><res protocolInfo="http-get:*:image/jpeg:DLNA.ORG_PN=JPEG_MED" size="92258" resolution="1024x768">http://dms.invalid/img.jpg</res><res protocolInfo="http-get:*:image/jpeg:DLNA.ORG_PN=JPEG_TN" size="5000" resolution="160x120">http://dms.invalid/thumb.jpeg</res></item></DIDL-Lite>'''


def soap_response(result=DIDL, total="2", returned="1"):
    return ("<?xml version=\"1.0\"?><s:Envelope xmlns:s=\"http://schemas.xmlsoap.org/soap/envelope/\"><s:Body><u:BrowseResponse xmlns:u=\"urn:schemas-upnp-org:service:ContentDirectory:1\"><Result>" + escape(result) + "</Result><NumberReturned>" + returned + "</NumberReturned><TotalMatches>" + total + "</TotalMatches></u:BrowseResponse></s:Body></s:Envelope>").encode()


def entry(title, eid, kind="item", size=92258, res_type="image/jpeg"):
    e = {"type": kind, "id": eid, "parent_id": "v1", "child_count": None, "title": title, "upnp_class": "object.item.imageItem" if kind == "item" else "object.container", "resources": []}
    if kind == "item":
        e["resources"] = [{"url": "http://dms.invalid/" + eid + ".jpg", "protocol_info": "http-get:*:" + res_type + ":DLNA.ORG_PN=JPEG_MED", "size": size, "resolution": "1024x768"}]
    return e


class DlnaParsingTests(unittest.TestCase):
    def test_device_description_resolves_control_url_and_names(self):
        d = dlna.parse_device_description(DESC, "http://192.0.2.10:2869/dms_descr.xml")
        self.assertEqual(d["friendly_name"], "Synthetic DMS")
        self.assertEqual(d["device_type"], "urn:schemas-upnp-org:device:MediaServer:1")
        self.assertTrue(d["content_directory_url"].endswith("/ContentDirectory/control"))
        self.assertEqual(d["content_directory_scpd"], "http://192.0.2.10:2869/dms_cds.xml")

    def test_browse_response_parses_container_item_resources_and_counts(self):
        p = dlna.parse_browse_response(soap_response())
        self.assertEqual(p["total_matches"], 2); self.assertEqual(p["number_returned"], 1)
        self.assertEqual(len(p["entries"]), 2)
        item = p["entries"][1]
        self.assertEqual(item["title"], "REROUTER-USB-02-image-jpeg")
        self.assertEqual(item["upnp_class"], "object.item.imageItem")
        self.assertEqual(item["resources"][0]["size"], 92258)
        self.assertEqual(item["resources"][0]["resolution"], "1024x768")
        self.assertEqual(len(item["resources"]), 2)

    def test_soap_fault_has_readable_error(self):
        fault = b'<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"><s:Body><s:Fault><faultcode>s:Client</faultcode><faultstring>No such object</faultstring></s:Fault></s:Body></s:Envelope>'
        with self.assertRaises(dlna.DlnaError):
            dlna.parse_browse_response(fault)
        with self.assertRaises(dlna.DlnaError):
            dlna.parse_device_description(b"not xml", "http://x")
        with self.assertRaises(dlna.DlnaError):
            dlna.parse_device_description(b"<root><device/></root>", "http://x")

    def test_browse_envelope_escapes_object_id_and_has_correct_action_fields(self):
        b = dlna.build_browse_envelope("a&b", 0, 50).decode()
        self.assertIn("a&amp;b", b); self.assertIn("BrowseDirectChildren", b); self.assertIn("ContentDirectory:1", b)

    def test_pick_resource_prefers_matching_expected_size_not_thumbnail(self):
        item = labserver.BY_KEY["usb02-image-jpeg"]
        entry_obj = entry(item["title"], "i1")
        self.assertEqual(labserver._pick_resource(entry_obj, item), "http://dms.invalid/i1.jpg")

    def test_allowlist_only_recognises_designated_titles_case_and_extension_insensitively(self):
        self.assertEqual(labserver.BY_TITLE[labserver.norm_title("REROUTER-USB-02-IMAGE-JPEG.JPG")]["key"], "usb02-image-jpeg")
        self.assertEqual(labserver.BY_TITLE[labserver.norm_title("rerouter-usb-01-test-pattern")]["key"], "usb01-jpeg")
        self.assertNotIn(labserver.norm_title("Personal photo 01.jpg"), labserver.BY_TITLE)
        self.assertEqual(len(labserver.ALLOW_ITEMS), 9)
        self.assertTrue(labserver.is_local_ipv4("192.168.10.20"))
        self.assertFalse(labserver.is_local_ipv4("8.8.8.8"))


class FakeClient:
    def browse(self, oid):
        if oid == "0": return {"entries": [entry("Storage", "Storage", "container")]}
        if oid == "Storage": return {"entries": [entry("Synthetic volume", "v1", "container")]}
        if oid == "v1": return {"entries": [entry("REROUTER-USB-02-image-jpeg", "allowed-1", "item", 92258), entry("Secret Personal Photo", "secret-1", "item", 111)]}
        raise AssertionError(oid)


class StateAndPolicyTests(unittest.TestCase):
    def test_scan_filters_non_allowlisted_and_tracks_hidden_count_without_storing_title(self):
        lab = labserver.MediaLab("192.168.10.20")
        lab.client = FakeClient()
        lab.scan()
        self.assertEqual(lab.hidden_count, 1)
        self.assertEqual(lab.results["usb02-image-jpeg"]["listed"], "pass")
        self.assertEqual(lab.results["usb02-image-jpeg"]["retrieval"], "untested")
        self.assertEqual(lab.results["usb01-jpeg"]["listed"], "untested")
        self.assertNotIn("Secret Personal Photo", json.dumps(lab.public_state()))
        self.assertEqual(lab.links["usb02-image-jpeg"], "http://dms.invalid/allowed-1.jpg")

    def test_verdicts_pass_fail_unsupported_untested(self):
        lab = labserver.MediaLab()
        r = lab.results["usb02-image-jpeg"]
        for k in ("listed", "retrieval", "integrity", "decode", "playback"): r[k] = "pass"
        self.assertEqual(lab.verdict(r), "pass")
        r["decode"] = "fail"; self.assertEqual(lab.verdict(r), "fail")
        r["decode"] = "unsupported"; self.assertEqual(lab.verdict(r), "unsupported")
        r["decode"] = "untested"; self.assertEqual(lab.verdict(r), "untested")

    def test_report_is_allowlist_only_and_has_no_network_identifiers_or_detail(self):
        lab = labserver.MediaLab("192.168.10.20")
        lab.description = {"friendly_name": "Jio Media Server", "device_type": "urn:schemas-upnp-org:device:MediaServer:1"}
        for k in ("listed", "retrieval", "integrity", "decode", "playback"): lab.results["usb01-jpeg"][k] = "pass"
        d = lab.report_dict(); raw = json.dumps(d)
        self.assertEqual(d["summary"]["pass"], 1); self.assertEqual(d["summary"]["total"], 9)
        self.assertNotIn("192.168.10.20", raw); self.assertNotIn("http://", raw); self.assertNotIn("source_ip", raw)
        self.assertNotIn("detail", d["files"][0]); self.assertEqual(d["privacy"]["allowlist_only"], True)
        self.assertNotIn("Jio Media Server", raw)
        self.assertNotIn("friendly_name", raw)
        self.assertEqual(d["files"][0]["verdict"], "pass")
        md = lab.report_markdown(); self.assertIn("USB-01", md); self.assertTrue(md.startswith("# ReRouter Media Lab report")); self.assertNotIn("Jio Media Server", md)

    def test_pillow_verification_uses_fresh_handle_and_runs_verify_before_load(self):
        events = []
        class Stub:
            def __init__(self, n):
                self.n = n; self.size = (4, 3); self.format = "PNG"; self.loaded = False
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def verify(self):
                events.append(("verify", self.n))
                if self.loaded: raise AssertionError("verify after load")
            def load(self):
                events.append(("load", self.n))
                if self.n != 1: raise AssertionError("loaded verifier handle instead of a fresh handle")
                self.loaded = True
        first, second = Stub(0), Stub(1)
        lab = labserver.MediaLab()
        with patch("PIL.Image.open", side_effect=[first, second]):
            ok = lab.decode_available("usb02-image-jpeg", b"synthetic bytes; PIL open is patched")
        self.assertTrue(ok)
        self.assertEqual(events, [("verify", 0), ("load", 1)])
        self.assertEqual(lab.results["usb02-image-jpeg"]["decode"], "pass")

    def test_scan_auto_reconnects_once_after_transient_dms_error(self):
        good = FakeClient()
        class Flaky:
            def __init__(self):
                self.calls = 0
            def browse(self, oid):
                self.calls += 1
                if self.calls == 1:
                    raise dlna.DlnaError('transient synthetic browse error')
                return good.browse(oid)
        flaky = Flaky()
        lab = labserver.MediaLab('192.168.10.20')
        lab.client = flaky
        lab.client_for = 'http://synthetic.invalid/desc.xml'
        with patch.object(labserver, 'DlnaClient', return_value=flaky):
            lab.scan()
        self.assertTrue(lab.scan_done)
        self.assertEqual(lab.results['usb02-image-jpeg']['listed'], 'pass')
        self.assertGreaterEqual(flaky.calls, 2)
        self.assertIn('Automatic reconnect succeeded', lab.task['recovery'])
        self.assertTrue(any(h.get('kind') == 'auto-recovery' for h in lab.history))
        self.assertEqual(lab.task['errors'], [])

    def test_progress_history_fields_are_public_state(self):
        lab = labserver.MediaLab('192.168.10.20')
        lab._set_progress(4, 9, 'Synthetic progress step')
        s = lab.public_state()
        self.assertEqual(s['task']['progress']['percent'], 44)
        self.assertEqual(s['task']['progress']['done'], 4)
        self.assertEqual(s['task']['progress']['total'], 9)
        self.assertEqual(s['history'], [])
        lab.history.append({'at': '2026-12-27T00:00:00Z', 'kind': 'retrieve+verify', 'summary': {'pass': 9, 'fail': 0, 'unsupported': 0, 'untested': 0}})
        self.assertEqual(lab.public_state()['history'][-1]['kind'], 'retrieve+verify')

    def test_single_file_check_history_counts_only_that_selection(self):
        lab = labserver.MediaLab()
        lab.client = object()
        for r in lab.results.values():
            for f in ("listed", "retrieval", "integrity", "decode", "playback"):
                r[f] = "pass"

        def fake_fetch(key, check=False):
            return b"synthetic selection test", "image/jpeg"

        with patch.object(lab, "fetch_blob", side_effect=fake_fetch), patch.object(lab, "decode_available", return_value=True):
            lab.check_listed(["usb02-image-jpeg"])
        h = lab.history[-1]
        self.assertEqual(h["items"], 1)
        self.assertEqual(h["selection"], ["usb02-image-jpeg"])
        self.assertEqual(h["retrieval_pass"], 1)
        self.assertEqual(h["integrity_pass"], 1)
        self.assertEqual(h["decode_pass"], 1)
        self.assertEqual(h["playback_pass"], 1)
        self.assertEqual(lab.task["progress"]["total"], 1)
        self.assertEqual(lab.task["progress"]["done"], 1)

    def test_observe_updates_browser_checks_and_rejects_bad_keys(self):
        lab = labserver.MediaLab()
        lab.observe("usb02-image-png", "decode", "pass", "HTMLImageElement")
        self.assertEqual(lab.results["usb02-image-png"]["decode"], "pass")
        lab.observe("usb02-image-png", "playback", "unsupported", "test")
        self.assertEqual(lab.verdict(lab.results["usb02-image-png"]), "unsupported")
        with self.assertRaises(KeyError): lab.observe("not-in-allowlist", "decode", "pass")
        with self.assertRaises(ValueError): lab.observe("usb02-image-png", "bogus", "pass")
        with self.assertRaises(ValueError): lab.observe("usb02-image-png", "decode", "weird")


class WebUiSourceTests(unittest.TestCase):
    def test_pdf_preview_requires_visible_confirmation_not_just_iframe_load(self):
        js = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("Document frame loaded; browser PDF viewer may display it", js)
        self.assertNotIn("PDF loaded in the browser document frame", js)
        self.assertIn("Confirm PDF page is visible", js)


class HttpSurfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab = labserver.MediaLab()
        cls.srv = labserver.make_server(cls.lab, 0)
        cls.port = cls.srv.server_address[1]
        cls.base = "http://127.0.0.1:" + str(cls.port)
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True); cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close()

    def test_health_state_and_csp(self):
        with urllib.request.urlopen(self.base + "/api/health") as r:
            self.assertEqual(r.status, 200); j = json.loads(r.read()); self.assertTrue(j["local_only"])
            csp = r.headers.get("Content-Security-Policy", ""); self.assertIn("default-src 'self'", csp); self.assertIn("frame-ancestors 'self'", csp); self.assertNotIn("frame-ancestors 'none'", csp)
        with urllib.request.urlopen(self.base + "/api/state") as r:
            s = json.loads(r.read()); self.assertEqual(len(s["results"]), 9); self.assertNotIn("source_ip", s); self.assertEqual(s["app"]["name"], "ReRouter Media Lab")
        with urllib.request.urlopen(self.base + "/") as r:
            body = r.read().decode(); self.assertIn("ReRouter Media Lab", body); self.assertIn("VISIBLE TASK STATUS", body)

    def test_media_is_not_served_without_allowlist_listing(self):
        try: urllib.request.urlopen(self.base + "/api/media/usb01-jpeg")
        except urllib.error.HTTPError as e: self.assertEqual(e.code, 409)
        else: self.fail("unlisted media was served")
        try: urllib.request.urlopen(self.base + "/api/media/" + urllib.parse.quote("../secret"))
        except urllib.error.HTTPError as e: self.assertEqual(e.code, 404)
        else: self.fail("unknown allowlist key was not rejected")

    def test_post_requires_lab_header_and_local_host(self):
        req = urllib.request.Request(self.base + "/api/scan", data=b"{}", method="POST", headers={"Content-Type": "application/json"})
        try: urllib.request.urlopen(req)
        except urllib.error.HTTPError as e: self.assertEqual(e.code, 403)
        else: self.fail("POST without lab header was accepted")
        c = HTTPConnection("127.0.0.1", self.port, timeout=5); c.request("GET", "/api/state", headers={"Host": "example.com"}); r = c.getresponse(); self.assertEqual(r.status, 403); r.read(); c.close()

    def test_report_export_has_only_safe_fields(self):
        with urllib.request.urlopen(self.base + "/api/report?format=json") as r:
            j = json.loads(r.read()); self.assertTrue(j["privacy"]["allowlist_only"]); self.assertEqual(len(j["files"]), 9); self.assertNotIn("detail", j["files"][0])
        with urllib.request.urlopen(self.base + "/api/report?format=md") as r:
            self.assertIn("# ReRouter Media Lab report", r.read().decode())


if __name__ == "__main__":
    unittest.main()
