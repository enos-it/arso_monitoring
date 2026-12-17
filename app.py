import json
import logging
from urllib.error import HTTPError, URLError

from flask import Flask, jsonify, render_template, request

import monitor


app = Flask(__name__)

TELEMETRY_TYPES = {
    "dogodekPosegSprememba": {
        "title": "Dogodek, poseg ali sprememba",
        "example": monitor.event,
    },
    "vrednostiPrvegaNivoja": {
        "title": "Vrednosti prvega nivoja",
        "example": monitor.value,
    },
    "kratkotrajnePovprecneVrednosti": {
        "title": "Kratkotrajne povprečne vrednosti",
        "example": monitor.value_avg,
    },
}


@app.get("/")
def index():
    return render_template(
        "index.html",
        telemetry_types=TELEMETRY_TYPES,
        event_options=[
            {"value": option.value, "label": option.name.replace("_", " ")}
            for option in monitor.DogodekPosegSpremembaOznaka
        ],
    )


@app.get("/parameters")
def parameters():
    try:
        parameters = monitor.get_parameters()
        if not isinstance(parameters, list) or not parameters:
            raise ValueError("Šifrant parametrov ni neprazen seznam.")
        if not all(
            isinstance(item, dict)
            and isinstance(item.get("sifra"), str) and item["sifra"]
            and isinstance(item.get("naziv"), str) and item["naziv"]
            for item in parameters
        ):
            raise ValueError("Šifrant vsebuje neveljaven parameter.")
        return jsonify([
            {
                "value": item["sifra"],
                "label": item["naziv"] + (" (neaktiven)" if item.get("aktiven") == "Ne" else ""),
            }
            for item in parameters
        ])
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        app.logger.warning("ARSO HTTP %s: %s", error.code, body)
        return jsonify(error=f"ARSO HTTP {error.code}: {body}"), 502
    except (URLError, TimeoutError, RuntimeError, json.JSONDecodeError, ValueError) as error:
        app.logger.warning("Nalaganje šifranta parametrov ni uspelo: %s", error)
        return jsonify(error=f"Nalaganje šifranta parametrov ni uspelo: {error}"), 502


@app.get("/measurement-units")
def measurement_units():
    try:
        units = monitor.get_measurement_units()
        if not isinstance(units, list) or not units:
            raise ValueError("Šifrant merskih enot ni neprazen seznam.")
        if not all(
            isinstance(item, dict)
            and isinstance(item.get("sifra"), str) and item["sifra"]
            and isinstance(item.get("naziv"), str) and item["naziv"]
            for item in units
        ):
            raise ValueError("Šifrant vsebuje neveljavno mersko enoto.")
        return jsonify([
            {
                "value": item["sifra"],
                "label": item["naziv"] + (" (neaktivna)" if item.get("aktiven") == "Ne" else ""),
            }
            for item in units
        ])
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        app.logger.warning("ARSO HTTP %s: %s", error.code, body)
        return jsonify(error=f"ARSO HTTP {error.code}: {body}"), 502
    except (URLError, TimeoutError, RuntimeError, json.JSONDecodeError, ValueError) as error:
        app.logger.warning("Nalaganje šifranta merskih enot ni uspelo: %s", error)
        return jsonify(error=f"Nalaganje šifranta merskih enot ni uspelo: {error}"), 502


@app.get("/boundary-types")
def boundary_types():
    try:
        boundary_types = monitor.get_boundary_types()
        if not isinstance(boundary_types, list) or not boundary_types:
            raise ValueError("Šifrant tipov mej ni neprazen seznam.")
        if not all(
            isinstance(item, dict)
            and isinstance(item.get("sifra"), str) and item["sifra"]
            and isinstance(item.get("naziv"), str) and item["naziv"]
            for item in boundary_types
        ):
            raise ValueError("Šifrant vsebuje neveljaven tip meje.")
        return jsonify([
            {
                "value": item["sifra"],
                "label": item["naziv"] + (" (neaktiven)" if item.get("aktiven") == "Ne" else ""),
            }
            for item in boundary_types
        ])
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        app.logger.warning("ARSO HTTP %s: %s", error.code, body)
        return jsonify(error=f"ARSO HTTP {error.code}: {body}"), 502
    except (URLError, TimeoutError, RuntimeError, json.JSONDecodeError, ValueError) as error:
        app.logger.warning("Nalaganje šifranta tipov mej ni uspelo: %s", error)
        return jsonify(error=f"Nalaganje šifranta tipov mej ni uspelo: {error}"), 502


@app.post("/send/<telemetry_type>")
def send(telemetry_type):
    if telemetry_type not in TELEMETRY_TYPES:
        return jsonify(error="Neznana vrsta telemetrije."), 404

    payload = request.get_json(silent=True)
    if not isinstance(payload, list) or not payload or not all(
        isinstance(item, dict) for item in payload
    ):
        return jsonify(error="Podatki morajo biti neprazen seznam objektov JSON."), 400

    try:
        result = monitor.send_event(api=telemetry_type, payload=payload)
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        app.logger.warning("ARSO HTTP %s: %s", error.code, body)
        return jsonify(error=f"ARSO HTTP {error.code}: {body}"), 502
    except (URLError, TimeoutError, RuntimeError, json.JSONDecodeError) as error:
        app.logger.warning("Pošiljanje telemetrije ni uspelo: %s", error)
        return jsonify(error=f"Pošiljanje ni uspelo: {error}"), 502

    return jsonify(result=result)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(host="127.0.0.1", port=5000)
