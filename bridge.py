"""Browser adapters. Dispatch and numerical work use the packaged project implementations."""

import json
import re
from dataclasses import replace
from datetime import UTC, datetime

GITHUB = "https://github.com/dimitrispasias57-eng/"
NOTE_ROOT = GITHUB + "EngineeringAICopilot/blob/main/notes/"


def assistant(body):
    from copilot import answer

    question = body["question"].strip()
    if not 0 < len(question) <= 2000:
        raise ValueError("Enter a question of 1–2,000 characters.")
    result = answer(question)
    scope = body.get("document", "both")
    notes = re.findall(r"\(notes/([\w-]+\.md)\)", result)
    if scope != "both" and any(n != scope for n in notes):
        result = "This answer needs a note outside the selection. Select both notes and try again."
        notes = []
    if result.startswith("Please clarify"):
        action = "clarify"
    elif result.startswith("# Electrical energy estimate"):
        action = "calculate"
    else:
        action = "note" if notes else "unsupported"
    return dict(
        action=action,
        engine="rules",
        answer=result,
        citations=[NOTE_ROOT + n for n in notes],
    )


def thermal(path, body):
    from thermoai.models import ASSETS

    from thermoai import lab

    if path == "evaluation":
        return json.loads((ASSETS / "benchmark.json").read_text())
    if path == "forecast":
        return lab.forecast(lab.Forecast.model_validate(body))
    operation = {
        "simulation": lab.simulation,
        "optimisation": lab.optimise,
        "anomalies": lab.anomalies,
    }[path]
    return operation(lab.Scenario.model_validate(body))


def hub_run(body):
    from hub.adapters import cooling, copilot, pipeline
    from hub.contracts import Output
    from hub.workbench import TOOLS, Task, dispatch

    def in_browser(service, path, data, **kwargs):
        if service == "thermo":
            return thermal(path.rsplit("/", 1)[-1], data)
        if service == "copilot" and path == "/ask":
            return {k: v for k, v in assistant(data).items() if k != "citations"}
        raise ValueError("Unsupported service")

    cooling.call = in_browser
    copilot.call = in_browser

    def cited(parameters):
        result = copilot.execute(parameters)
        return Output.model_validate(
            {
                **result.model_dump(),
                "citations": [
                    NOTE_ROOT + u.rsplit("/", 1)[-1] for u in result.citations
                ],
            }
        )

    TOOLS["copilot"] = replace(
        copilot.TOOL, execute=cited, source=GITHUB + "EngineeringAICopilot"
    )
    TOOLS["pipeline"] = replace(pipeline.TOOL, execute=pipeline.solve)
    return dispatch(Task(question=body["question"], tool=body.get("tool") or None))


def handle(path, body):
    if path == "copilot":
        result = assistant(body)
    elif path == "hub":
        result = hub_run(body)
        result["timestamp"] = datetime.now(UTC).isoformat()
        result["question"] = body["question"]
        result["runtime"] = "Browser Python · deterministic"
    elif path.startswith("thermal/"):
        result = thermal(path.split("/")[1], body)
    else:
        raise ValueError("Unknown operation")
    return json.dumps(result, allow_nan=False)
