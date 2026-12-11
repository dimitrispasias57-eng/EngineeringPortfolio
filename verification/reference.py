"""Refresh browser parity fixtures from running native single-user APIs."""

import json
from pathlib import Path
from urllib.request import Request, urlopen


def post(url, data):
    request = Request(
        url,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=60) as response:
        return json.load(response)


if __name__ == "__main__":
    settings = {
        "seed": 122,
        "scenario": "degradation",
        "load": 1.05,
        "ambient_offset": 1,
    }
    thermal = post("http://127.0.0.1:8732/api/simulation", settings)
    strategies = post("http://127.0.0.1:8732/api/optimisation", settings)
    pipe = "Hydrogen pipeline 25 km, 400 mm, 7 MPa absolute, 300 K, 3 kg/s, 18 um."
    payload = post("http://127.0.0.1:8789/api/run", {"question": pipe})
    assert payload["status"] == "ok"
    result = {
        "settings": settings,
        "strategies": strategies,
        "alerts": thermal["alerts"],
        "sample": thermal["points"][71],
        "pipeline_question": pipe,
        "profile": payload["result"]["series"][0]["points"],
    }
    Path(__file__).with_name("reference.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
