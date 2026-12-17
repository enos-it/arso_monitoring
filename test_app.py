import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import monitor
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

    @patch("app.monitor.get_parameters")
    def test_parameter_options_include_names_and_inactive_status(self, get_parameters):
        get_parameters.return_value = [
            {"sifra": "PAR_1", "naziv": "Parameter", "aktiven": "Da"},
            {"sifra": "PAR_2", "naziv": "Drugi", "aktiven": "Ne"},
        ]
        response = self.client.get("/parameters")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [
            {"value": "PAR_1", "label": "Parameter"},
            {"value": "PAR_2", "label": "Drugi (neaktiven)"},
        ])

    @patch("app.monitor.get_parameters")
    def test_parameter_errors_are_reported(self, get_parameters):
        for result in ([], {}, [{"sifra": "PAR_1"}]):
            with self.subTest(result=result):
                get_parameters.return_value = result
                response = self.client.get("/parameters")
                self.assertEqual(response.status_code, 502)
                self.assertIn("error", response.json)
        get_parameters.side_effect = URLError("povezava ni uspela")
        response = self.client.get("/parameters")
        self.assertEqual(response.status_code, 502)
        self.assertIn("error", response.json)

    @patch("monitor.urlopen")
    @patch("monitor.get_access_token", return_value="token")
    def test_parameters_request_uses_full_list_without_timestamp(self, get_token, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps([{"sifra": "PAR_1"}]).encode("utf-8")
        self.assertEqual(monitor.get_parameters(), [{"sifra": "PAR_1"}])
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, f"{monitor.BASE_URL}/prenosArsoSifrant/readSiParameterSeznam")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer token")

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
