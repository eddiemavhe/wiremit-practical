import json
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


BASE_URL = "http://127.0.0.1:8000"


class ApiTests(unittest.TestCase):
    def test_health(self):
        with urlopen(BASE_URL + "/health", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response), {"status": "ok"})

    def test_create_rejects_amount_below_minimum(self):
        request = Request(
            BASE_URL + "/transfers",
            data=json.dumps({
                "customer_id": 1,
                "recipient_id": 1,
                "amount": "9.99",
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with self.assertRaises(HTTPError) as rejected:
            urlopen(request, timeout=5)

        with rejected.exception as response:
            self.assertEqual(response.code, 400)



