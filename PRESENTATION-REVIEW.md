# Portfolio presentation review

Local prepublication review, 11 December 2026. This review covers the homepage, five case studies, six captioned walkthroughs and their links to the existing applications. Each result below describes the revision tested locally. The deployment workflow records the public result when a revision is approved and pushed.

## What visitors can check

| Project | Demonstration | Evidence and scope |
|---|---|---|
| [ThermoAI](studies/thermo.html) | Compare cooling controllers, change ambient temperature, inspect a forecast and simulate cooling failure. | On 14 held-out synthetic episodes, 30-minute forecast MAE was 0.431 °C for nominal physics, 0.066 °C for the hybrid and 0.065 °C for feature-matched ridge. The paired interval for the hybrid controller's energy difference spanned zero. |
| [Engineering AI Hub](studies/hub.html) | Run all four tools and download a report. | Deterministic routing passed 30/30 repeated integration cases. The native local-model path previously scored 14/30. All 51 browser pressures matched the native solver for the tested configuration. Physical accuracy needs an independent reference. |
| [Engineering AI Copilot](studies/copilot.html) | Supply the missing COP for a chiller and inspect the cited 20 kWh result. | Each revised engine passed 65/70 project-authored cases. Each completed 33/36 supported calculations, and all 33 returned values matched their references. |
| [H2PipeBench](studies/pipe.html) | Inspect the pressure and temperature profiles, then shorten the coupled example from 50 km to 40 km. | The observed pressure drop fell from 87.931 to 70.760 kPa. Results apply to the model and specified operating point. |
| [MicroStructAI](studies/micro.html) | Load the built-in synthetic ring and inspect the proposed contour and review state. | The demo produced a proposed mask and zero approved observations. The separate threshold benchmark uses synthetic images. The Hub retrieves its archived results. |

## Visitor and regression checks

- Fresh browser sessions exercised the three flagship apps, source citations, missing inputs, unsupported requests and report downloads. Pressure samples, 33 cooling-controller metrics, selected telemetry and alerts were compared with the native numerical reference. The two public Streamlit apps were exercised through their visible controls. A script-only HTTP client encountered redirect loops on those two hosts. [Browser test](verification/browser.py) · [Native reference](verification/reference.json)
- All six H.264 films played. The timed captions covered each film from start to finish and matched its HTML transcript. Film lengths are 2:13 for ThermoAI, 2:24 for the Hub, 2:03 for the Copilot, 1:22 for H2PipeBench, 1:18 for MicroStructAI and 1:30 for the overview. The detailed films and overview include English captions and downloadable narration scripts. Instructions for adding a personally recorded voice track are in the [README](README.md).
- The homepage and five case studies fitted 1280-, 390- and 320-pixel widths. Keyboard checks exercised the skip link and transcript controls. The five PDFs, project images, CV and scripts were checked. Browser checks reported no uncaught application errors. [Visitor test](verification/presentation.py)
- All 217 internal references and fragment targets inspected across ten pages resolved. The linked GitHub resources, Crossref citation and conference abstract responded successfully. The two research hosts required a browser session.
- Axe reported zero automated WCAG 2 A/AA and 2.1 A/AA violations on the six presentation pages in the desktop scan. These automated checks cover only part of accessibility. In a local homepage load, the browser reported approximately 237 kB of subresources. It requested zero MP4s on initial load. Transfer and timing in production depend on the network and cache.
- Local application tests passed for ThermoAI (33), the Hub (15) and the Copilot (20). The ThermoAI release audit reported 98.43% coverage and the local rerun reported 98.44%. The presentation revision preserves the browser runtime archive, package lock, worker and scientific application code from the preceding deployment.
- Gitleaks 8.30.1 reported zero credential findings in the staged Pages file set, including nested archives. New presentation text was also searched for private workspace paths. The working material used the existing public CV, public educational and career details, a public contact email, released research interfaces and synthetic examples.

## Career presentation review

The editorial review used five audience perspectives. A second AI reviewer assessed the supplied outline and evidence. The browser checks above were performed separately.

| Reader | What the presentation makes available |
|---|---|
| Recruiter | Name, qualifications, location, role interests, project summaries, CV and contact on the homepage. |
| Applied AI manager | Measured routing results, deterministic execution, optional local model and clarification examples. |
| Scientific ML engineer | Held-out forecast errors, the matched-feature baseline, uncertainty in energy savings and synthetic-data limits. |
| Senior software engineer | Architecture, input validation, adapter boundaries, native comparisons, test code and deployment workflow. |
| Industrial engineering manager | Intended users, realistic operating scenarios, reports and the distinction between simulated outcomes and measured plant performance. |

## Hosting and identification

The approved deployment target is the existing GitHub Pages site with the two existing public Streamlit research demos. Expected additional hosting or API cost is zero. Visitors can run the public examples with the portfolio owner's computer switched off. Browser computation needs the public package CDN on a first load. The site includes the existing public CV, name, academic and research history, Cyprus location, public GitHub account and contact email. The revision omits a personal photograph and an unverified LinkedIn address. Private study notes and job application materials sit outside the deployable file set.
