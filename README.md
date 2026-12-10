# Capstone — Walmart × Meridian portfolio research
AI announcement: ChatGPT assisted with code integration, testing design and draft documentation on Dec 7, 2026. My final analysis and decision require my review; I do not claim completed verification here. Education, not investment advice.

## Run
Python 3.10+; from repository root:
```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8503
```
**Local application:** [http://localhost:8503/](http://localhost:8503/)

On Windows, if `python` is not recognized, use:
```cmd
py -m pip install -r requirements.txt
py -m streamlit run app.py --server.port 8503
```
Keep the terminal open while using the application. This localhost link works only on the computer running the Streamlit server; reviewers must launch the app locally first. It is not a public deployment.

 The dashboard defaults to historical data when a saved snapshot exists. Otherwise it uses clearly labeled synthetic training estimates. In the sidebar click **Download and freeze actual historical prices** once, then select the historical checkbox if needed. CLI: `python engine.py`; tests: `python -m unittest -v test_engine`. Historical mode reads a frozen CSV, never silently downloads revised values. On Windows run `py -m investment.evidence` once (or `python -m investment.evidence` on other systems) to acquire the snapshot (if permitted by data license); preserve data/monthly_prices.csv and data/snapshot.json. If unavailable use the explicitly synthetic mode. No historical data vintage guarantee.

## Design
Reuses [Project 1](https://github.com/jmcdonald207/Walmart-project-1-submission-V3) pro forma and FCFF DCF, and [Project 2](https://github.com/jmcdonald207/lab13/tree/main/final%20version%20one) optimizer and price downloader, preserved under corporate/ and investment/. Original visible outputs are in sources/; not capstone executions. The capstone passes relative EV downside into a hypothetical exposure-weighted annual VT stress: drag = exposure × max(0, 1 − downside EV/base EV), capped at 100% severity. This is an analyst scenario convention, not an estimated actual holding or annual stock return. The 1% default is illustrative. Portfolio search is on a 5% grid with 6.5% return and 3% reserve rules; SGOV alone is assumed eligible. The dashboard displays a conditional filing-based equity bridge; the portfolio interface still uses EV. See [WACC rationale](docs/wacc-justification.md) and [equity reconciliation](docs/equity-reconciliation.md).

## AI component
`ai_review.py::call_ai` requests an independent qualitative challenge; `guard` rejects invalid category/schema. Set GENAI_API_KEY, GENAI_BASE_URL and GENAI_MODEL in your local shell using [Purdue instructions](https://docs.rcac.purdue.edu/services/genai/api/). Never commit credentials. If API unavailable, copy exact displayed prompt, paste actual model output and independently verify/correct it, then download the record. AI never edits financial values. Unreviewed output is not evidence.

## Status
Draft research system; no live investment. The AI-assisted prediction is in docs/locked-prediction.md; the comparison must run after its commit. I must complete independent AI review, cold run, video links/transcripts and final review. See docs/validation-and-ai-use.md and docs/manifest.md.

## Grading-feedback repairs
See [feedback closure register](docs/feedback-closure.md), [data card](docs/data-card.md), and [recording checklist](docs/recording-checklist.md). The 50 bp annual buffer is a scenario assumption, not a statistically calibrated estimate. Same-data equal weight and 60/40 are shown alongside the constrained portfolio. Full mandate is never certified merely because return and reserves pass.

## Evidence-based mandate checks
See [mandate evidence protocol](docs/mandate-evidence.md). Upload actual normalized holdings, starting portfolio/turnover, and liquidity evidence in the sidebar. No assumed starting weights or issuer exposure are substituted. Run `py -m unittest -v test_engine test_compliance` on Windows. Historical reserve losses are computed from the frozen price series. The optimizer still screens return and reserves; the separate compliance layer checks its candidate.

## Simultaneous full mandate optimizer
The dashboard now retains the original 5% return/reserve screen and separately solves a continuous minimum-variance portfolio with every supported numerical constraint enforced simultaneously. Install updated requirements and run `py -m unittest -v test_engine test_compliance test_full_optimizer`. Upload same-date complete actual evidence and enable frozen historical prices. No missing input is substituted. See docs/full-optimization.md.
