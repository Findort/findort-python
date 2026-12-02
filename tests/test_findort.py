import json
import os
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from findort import Location, Findort, FindortError

RESULT = {
    "id": "N1", "label": "Bundesplatz 3, 3011 Bern", "name": "Bundesplatz 3", "type": "address",
    "category": "place:house", "location": {"lat": 46.9465, "lon": 7.4443},
    "address": {"street": "Bundesplatz", "housenumber": "3", "postcode": "3011", "city": "Bern", "countryCode": "CH"},
}


def fake(status, body, seen):
    def transport(url, headers):
        seen.append((url, headers))
        return status, json.dumps(body).encode()
    return transport


class FindortTest(unittest.TestCase):
    def test_geocode(self):
        seen = []
        o = Findort("sk_x", base_url="http://api.test/", lang="de", country=["ch", "li"], transport=fake(200, {"results": [RESULT]}, seen))
        p = o.geocode("Bundesplatz 3", near=(46.9, 7.4), types=["address"])
        self.assertEqual(p.city, "Bern")
        self.assertEqual(p.location, Location(46.9465, 7.4443))
        q = parse_qs(urlparse(seen[0][0]).query)
        self.assertEqual(q["country"], ["ch,li"])
        self.assertEqual(q["near"], ["46.9,7.4"])
        self.assertEqual(q["limit"], ["1"])
        self.assertEqual(seen[0][1]["Authorization"], "Bearer sk_x")

    def test_min_length(self):
        seen = []
        o = Findort(min_length=3, transport=fake(200, {"results": [RESULT]}, seen))
        self.assertEqual(o.search("Be "), [])
        self.assertIsNone(o.geocode("  "))
        self.assertEqual(seen, [])
        self.assertEqual(len(o.search("Bär")), 1)
        self.assertEqual(len(o.search("Au", min_length=1)), 1)
        self.assertNotIn("min_length", parse_qs(urlparse(seen[1][0]).query))
        self.assertEqual(len(seen), 2)

    def test_error(self):
        o = Findort(transport=fake(403, {"error": {"code": "origin_not_allowed", "message": "no"}}, []))
        with self.assertRaises(FindortError) as ctx:
            o.search("x")
        self.assertEqual((ctx.exception.status, ctx.exception.code), (403, "origin_not_allowed"))

    def test_distance(self):
        self.assertAlmostEqual(Location(46.948, 7.447).distance_to(Location(47.377, 8.540)), 95, delta=3)

    def test_timeout_and_redirect(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.startswith("/slow"):
                    time.sleep(0.5)
                    self.send_response(200)
                    self.end_headers()
                    return
                self.send_response(302)
                self.send_header("Location", "http://elsewhere.test/steal")
                self.end_headers()

            def log_message(self, *args):
                pass

        srv = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_port}"
        try:
            with self.assertRaises(FindortError) as ctx:
                Findort("sk_x", base_url=base + "/slow", timeout=0.1).search("x")
            self.assertEqual(ctx.exception.code, "timeout")
            with self.assertRaises(FindortError) as ctx:
                Findort("sk_x", base_url=base).search("x")
            self.assertEqual(ctx.exception.code, "redirect_refused")
        finally:
            srv.shutdown()

    @unittest.skipUnless(os.environ.get("FINDORT_BASE_URL"), "live test needs FINDORT_BASE_URL")
    def test_live(self):
        o = Findort(os.environ.get("FINDORT_KEY"), base_url=os.environ["FINDORT_BASE_URL"], lang="de")
        p = o.geocode("Zytglogge Bern", country="ch")
        self.assertIsNotNone(p)
        self.assertEqual(p.country_code, "CH")
        self.assertTrue(o.reverse(46.9465, 7.4443, limit=1))


if __name__ == "__main__":
    unittest.main()
