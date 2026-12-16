import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from app import app


class TelemetryAppTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index_contains_all_editors(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        for endpoint in (
            b"dogodekPosegSprememba",
            b"vrednostiPrvegaNivoja",
            b"kratkotrajnePovprecneVrednosti",
        ):
            self.assertIn(endpoint, response.data)

    @patch("app.monitor.send_event")
    def test_each_endpoint_sends_the_edited_payload(self, send_event):
        payload = [{"parameterSeznam": [{"vrednost": 3.5}], "opomba": "test"}]
        send_event.return_value = {"status": "ok"}
        for endpoint in (
            "dogodekPosegSprememba",
            "vrednostiPrvegaNivoja",
            "kratkotrajnePovprecneVrednosti",
        ):
            with self.subTest(endpoint=endpoint):
                response = self.client.post(f"/send/{endpoint}", json=payload)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json, {"result": {"status": "ok"}})
                send_event.assert_called_with(api=endpoint, payload=payload)

    @patch("app.monitor.send_event")
    def test_invalid_requests_are_not_sent(self, send_event):
        for payload in (None, {}, [], [1]):
            with self.subTest(payload=payload):
                response = self.client.post("/send/dogodekPosegSprememba", json=payload)
                self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post("/send/unknown", json=[{}]).status_code, 404)
        send_event.assert_not_called()

    @patch("app.monitor.send_event")
    def test_upstream_errors_are_reported(self, send_event):
        errors = (
            RuntimeError("ARSO HTTP 400: napačni podatki"),
            URLError("povezava ni uspela"),
            HTTPError("https://example.invalid", 401, "Unauthorized", {}, io.BytesIO(b"denied")),
        )
        for error in errors:
            with self.subTest(error=error):
                send_event.side_effect = error
                response = self.client.post("/send/dogodekPosegSprememba", json=[{}])
                self.assertEqual(response.status_code, 502)
                self.assertIn("error", response.json)


if __name__ == "__main__":
    unittest.main()
