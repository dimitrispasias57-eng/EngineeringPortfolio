# Dimitris Pasias · Engineering portfolio

[Open the portfolio](https://dimitrispasias57-eng.github.io/EngineeringPortfolio/) · [Industry CV](assets/dimitris-pasias-cv.pdf) · [Accessibility and hosting audit](ACCESSIBILITY.md) · [Verification and scientific limits](AUDIT.md)

A mechanical engineer's portfolio of scientific software, numerical simulations and source-grounded engineering tools. The three flagship demos run the original Python implementations on the visitor's device in a WebAssembly worker. Each tab has its own memory. Running a demo downloads a pinned Pyodide distribution and scientific packages from jsDelivr. The host and CDN receive ordinary asset requests. Questions, calculation inputs and results stay in the tab unless the visitor downloads or shares a report.

| Demo | Execution and evidence |
|---|---|
| [ThermoAI](https://dimitrispasias57-eng.github.io/EngineeringPortfolio/thermo/) | Live synthetic simulation, controller comparison, forecast and detection. The model-comparison table reports a precomputed held-out experiment. |
| [Engineering AI Hub](https://dimitrispasias57-eng.github.io/EngineeringPortfolio/hub.html) | Deterministic routing, live public H2PipeBench solver, live cooling comparison, cited calculation and checksum-verified microscopy archive lookup. New microscopy inference is unavailable. |
| [Engineering AI Copilot](https://dimitrispasias57-eng.github.io/EngineeringPortfolio/copilot.html) | Deterministic retrieval and calculations using the two published notes. The separate recorded walkthrough shows the optional local model. |

## Serve and verify

Serve this directory over HTTPS or loopback HTTP. The distributable site is checked in, so viewing and publishing require no Python backend. From the repository root:

```sh
python -m http.server 8795 --bind 127.0.0.1
```

With Playwright installed, run the browser checks from a second shell. Set the base URL to a local preview or the published site.

```sh
python -m pip install playwright==1.65.3
python -m playwright install chromium
python verification/browser.py http://127.0.0.1:8795/
```

The test drives the visible controls, verifies downloads and compares the results with [native reference values](verification/reference.json). To regenerate those references, start the native Hub and ThermoAI as documented in their repositories, then run `python verification/reference.py`.

## Rebuild from public source

Clone [ThermoAI](https://github.com/dimitrispasias57-eng/ThermoAI), [EngineeringAICopilot](https://github.com/dimitrispasias57-eng/EngineeringAICopilot), [EngineeringAIHub](https://github.com/dimitrispasias57-eng/EngineeringAIHub) and [H2PipeBench](https://github.com/dimitrispasias57-eng/H2PipeBench) into sibling directories. Check out the commits listed in [the runtime manifest](runtime.json). The build uses only the public H2PipeBench package and separately attributed public benchmark data. No model is retrained. The HTTP adapters are replaced by in-process function calls in [bridge.py](bridge.py).

```sh
python -m pip install markdown-it-py
python build.py --thermo ../ThermoAI --copilot ../EngineeringAICopilot --hub ../EngineeringAIHub --pipe ../H2PipeBench
```

The browser checks the runtime archive's SHA-256 before importing it. Upstream MIT notices are included in the archive and the public microscopy data retains its attribution. The site code is MIT-licensed. The CV, recordings and screenshots are portfolio materials. Third-party packages retain their upstream licences.

## Suggested GitHub profile pins

ThermoAI, EngineeringAIHub, EngineeringAICopilot, H2PipeBench, microstructai-reproducible-benchmark and EngineeringPortfolio.

