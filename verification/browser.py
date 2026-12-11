"""Black-box browser checks against local preview or anonymous public HTTPS."""

import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

ref = json.loads(Path(__file__).with_name("reference.json").read_text(encoding="utf-8"))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("base")
parser.add_argument("--channel")
args = parser.parse_args()
base = args.base.rstrip("/") + "/"


def near(value, expected):
    assert math.isclose(value, expected, rel_tol=1e-7, abs_tol=1e-8), (value, expected)


def ask(page, example=None, question=None):
    if example is not None:
        page.locator("#example").select_option(index=example)
    if question:
        page.locator("#question").fill(question)
    page.locator("#submit").click()
    page.wait_for_function(
        "!document.getElementById('submit').disabled", timeout=160000
    )
    assert page.locator("#out").is_visible(), page.locator("#status").inner_text()
    return page.locator("#out").inner_text()


def report(page):
    with page.expect_download() as job:
        page.locator("#out button").click()
    return job.value.path().read_text(encoding="utf-8")


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=args.channel)
    context = browser.new_context()
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    assert page.goto(base).ok
    assert page.get_by_role("heading", level=1).is_visible()
    for media in page.locator("video source, video track, video, .figure img").all():
        src = media.get_attribute("src") or media.get_attribute("poster")
        assert page.request.get(base + src).ok, src
    assert (
        page.request.get(base + "assets/dimitris-pasias-cv.pdf")
        .body()
        .startswith(b"%PDF")
    )
    page.get_by_role("link", name="Try Engineering AI Copilot").click()
    page.wait_for_load_state("load")
    assert "0.3 kWh" in ask(page, 0)
    assert "2.55 kWh" in ask(page, question="The submeter read a steady 850 W for 3 hours. What did that consume in kWh?")
    assert "More information needed" in ask(page, question="A 2.4 kW pump ran for half an hour. Estimate the electrical energy.")
    assert "0 kWh" in ask(page, question="How much energy did a 9 kW motor use in 0 minutes?")

    assert (
        "COP" in ask(page, 1)
        and "More information needed" in page.locator("#out").inner_text()
    )
    assert "20 kWh" in ask(page, 2)
    assert report(page).count("EngineeringAICopilot/blob/main/notes/") == 2
    assert "hours" in ask(page, 3)
    assert page.locator("#out a").count() == 1
    page.locator("#scope").select_option("heat-removal.md")
    assert "outside the selection" in ask(page, 3)
    assert "Outside the supported scope" in ask(page, 4)
    print(
        "Copilot: note, scoped evidence, two calculations, clarification, unsupported and report",
        flush=True,
    )
    page.goto(base + "hub.html")
    ask(page, question=ref["pipeline_question"])
    pipeline = json.loads(report(page))
    profile = pipeline["result"]["series"][0]["points"]
    assert len(profile) == len(ref["profile"]) == 51
    for actual, expected in zip(profile, ref["profile"], strict=True):
        near(actual[0], expected[0])
        near(actual[1], expected[1])
    assert page.locator("canvas").is_visible()
    assert "Cooling comparison" in ask(page, 1)
    assert "21 kWh" in ask(page, 2)
    assert "c03" in ask(page, 3)
    assert "More information needed" in ask(page, 4)
    assert "Check the inputs" in ask(
        page, question="Pipe diameter 0 mm and length 72000 m"
    )
    assert "Unavailable" in ask(page, question="Diagnose this cell image")
    page.locator("#scope").select_option("microscopy")
    assert "c14" in ask(page, question="Look up c14")
    print(
        "Hub: 51 native pressure points, four adapters, explicit routing, limits, reports and plot",
        flush=True,
    )
    page.goto(base + "thermo/")
    page.wait_for_function(
        "document.getElementById('status').textContent.includes('Synthetic run')",
        timeout=160000,
    )
    values = ref["settings"]
    page.locator("#scenario").select_option(values["scenario"])
    for field, key in [
        ("seed", "seed"),
        ("load", "load"),
        ("offset", "ambient_offset"),
    ]:
        page.locator("#" + field).fill(str(values[key]))
    page.locator("#run").click()
    page.wait_for_function(
        "document.getElementById('status').textContent.includes('Seed 122')",
        timeout=160000,
    )
    with page.expect_download() as job:
        page.locator("#export").click()
    data = json.loads(job.value.path().read_text(encoding="utf-8"))
    assert len(data["episode"]["points"]) == 144
    for strategy, metrics in ref["strategies"].items():
        for key, v in metrics.items():
            near(data["strategies"][strategy][key], v)
    for k in ("room_c", "server_c", "electric_kw"):
        near(data["episode"]["points"][71][k], ref["sample"][k])
    assert data["episode"]["alerts"] == ref["alerts"]
    assert page.locator("#models tr").count() >= 5
    assert "User guide" in page.get_by_text("User guide", exact=True).inner_text()
    page.get_by_text("User guide", exact=True).click()
    assert page.locator("article").inner_text()
    print(
        "ThermoAI: perturbed simulation, 33 controller metrics, telemetry, alerts, model table, guide and export",
        flush=True,
    )
    for path in ["", "copilot.html", "hub.html", "thermo/"]:
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(base + path)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (
            path
        )
    assert not errors, errors
    print("Mobile layout and uncaught application errors checked", flush=True)
