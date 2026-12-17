import io
import json
import unittest
from html.parser import HTMLParser
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import monitor
from app import app


class TelemetryDataParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_telemetry_data = False
        self.data = ""

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("id") == "telemetry-data":
            self.in_telemetry_data = True

    def handle_data(self, data):
        if self.in_telemetry_data:
            self.data += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_telemetry_data = False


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

    def test_first_level_parameter_editor_uses_fld_fields(self):
        parser = TelemetryDataParser()
        parser.feed(self.client.get("/").get_data(as_text=True))
        telemetry = json.loads(parser.data)
        parameter = telemetry["vrednostiPrvegaNivoja"]["example"][0]["parameterSeznam"][0]
        self.assertEqual(set(parameter), {
            "siParameterSifra", "siMerskaEnotaSifra",
            "vrednostFld", "siStatusMeritevSimbol",
        })
        self.assertIsInstance(parameter["vrednostFld"], (int, float))
        self.assertEqual(parameter["siStatusMeritevSimbol"], "V")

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

    @patch("app.monitor.get_measurement_units")
    def test_measurement_unit_options_include_names_and_inactive_status(self, get_units):
        get_units.return_value = [
            {"sifra": "KGM", "naziv": "kilogram", "aktiven": "Da"},
            {"sifra": "M", "naziv": "meter", "aktiven": "Ne"},
        ]
        response = self.client.get("/measurement-units")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [
            {"value": "KGM", "label": "kilogram"},
            {"value": "M", "label": "meter (neaktivna)"},
        ])

    @patch("app.monitor.get_measurement_units")
    def test_measurement_unit_errors_are_reported(self, get_units):
        for result in ([], {}, [{"sifra": "KGM"}]):
            with self.subTest(result=result):
                get_units.return_value = result
                response = self.client.get("/measurement-units")
                self.assertEqual(response.status_code, 502)
                self.assertIn("error", response.json)
        get_units.side_effect = URLError("povezava ni uspela")
        response = self.client.get("/measurement-units")
        self.assertEqual(response.status_code, 502)
        self.assertIn("error", response.json)

    @patch("app.monitor.get_boundary_types")
    def test_boundary_type_options_include_names_and_inactive_status(self, get_boundary_types):
        get_boundary_types.return_value = [
            {"sifra": "TIP_1", "naziv": "Zgornja meja", "aktiven": "Da"},
            {"sifra": "TIP_2", "naziv": "Spodnja meja", "aktiven": "Ne"},
        ]
        response = self.client.get("/boundary-types")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [
            {"value": "TIP_1", "label": "Zgornja meja"},
            {"value": "TIP_2", "label": "Spodnja meja (neaktiven)"},
        ])

    @patch("app.monitor.get_boundary_types")
    def test_boundary_type_errors_are_reported(self, get_boundary_types):
        for result in ([], {}, [{"sifra": "TIP_1"}]):
            with self.subTest(result=result):
                get_boundary_types.return_value = result
                response = self.client.get("/boundary-types")
                self.assertEqual(response.status_code, 502)
                self.assertIn("error", response.json)
        get_boundary_types.side_effect = URLError("povezava ni uspela")
        response = self.client.get("/boundary-types")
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

    @patch("monitor.urlopen")
    @patch("monitor.get_access_token", return_value="token")
    def test_measurement_units_request_uses_full_list_without_timestamp(self, get_token, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps([{"sifra": "KGM"}]).encode("utf-8")
        self.assertEqual(monitor.get_measurement_units(), [{"sifra": "KGM"}])
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            f"{monitor.BASE_URL}/prenosArsoSifrant/readSiMerskaEnotaSeznam",
        )
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer token")

    @patch("monitor.urlopen")
    @patch("monitor.get_access_token", return_value="token")
    def test_boundary_types_request_uses_full_list_without_timestamp(self, get_token, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps([{"sifra": "TIP_1"}]).encode("utf-8")
        self.assertEqual(monitor.get_boundary_types(), [{"sifra": "TIP_1"}])
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            f"{monitor.BASE_URL}/prenosArsoSifrant/readSiTipMejeSeznam",
        )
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
