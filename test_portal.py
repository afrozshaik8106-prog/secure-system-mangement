import http.cookiejar
import json
import os
import unittest
import urllib.request

os.environ.setdefault("DATABASE_URL", "")

import portal
import secure_management


class UnitTests(unittest.TestCase):
    def test_password_hash(self):
        hashed = portal.hash_password("Secret@123")
        self.assertTrue(portal.check_password("Secret@123", hashed))
        self.assertFalse(portal.check_password("Wrong@123", hashed))

    def test_km_between(self):
        dist = secure_management.km_between(9.512, 77.634, 9.516, 77.631)
        self.assertGreater(dist, 0)
        self.assertLess(dist, 2)

    def test_rain_percent(self):
        self.assertEqual(secure_management.rain_percent(0), 0)
        self.assertEqual(secure_management.rain_percent(300), 100)


class IntegrationTests(unittest.TestCase):
    base = "http://localhost:8000"

    def test_portal_page(self):
        with urllib.request.urlopen(self.base + "/portal", timeout=10) as res:
            self.assertEqual(res.status, 200)

    def test_live_weather(self):
        with urllib.request.urlopen(self.base + "/api/live?lat=9.512&lng=77.634", timeout=10) as res:
            self.assertEqual(res.status, 200)
            data = json.loads(res.read().decode())
            self.assertIn("temp", data)

    def test_role_logins(self):
        creds = [
            ("citizen", "", ""),
            ("rescue", "9000000001", "Rescue@123"),
            ("field", "9000000002", "Field@123"),
            ("admin", "9000000003", "Admin@123"),
        ]
        for role, mob, pwd in creds:
            cj = http.cookiejar.CookieJar()
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
            req = urllib.request.Request(
                self.base + "/api/p/login",
                data=json.dumps({"role": role, "mobile": mob, "password": pwd}).encode(),
                headers={"Content-Type": "application/json"},
            )
            with opener.open(req, timeout=10) as res:
                self.assertEqual(res.status, 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
