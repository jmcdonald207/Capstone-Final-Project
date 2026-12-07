# Capstone — Walmart × Meridian portfolio research
AI announcement: ChatGPT assisted with code integration, testing design and draft documentation on Dec 7, 2026. Student must independently review and own the final analysis and decision. Education, not investment advice.

## Run
Python 3.10+; from repository root:
```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL printed by Streamlit. Default mode runs offline with course-authored training estimates, not market data. CLI: `python engine.py`; tests: `python -m unittest -v test_engine`. Optional historical mode retrieves 61 monthly adjusted prices per asset for Oct 2021–Oct 2026; network failure is explicit. No historical data vintage guarantee.

## Design
Reuses [Project 1](https://github.com/jmcdonald207/Walmart-project-1-submission-V3) pro forma and FCFF DCF, and [Project 2](https://github.com/jmcdonald207/lab13/tree/main/final%20version%20one) optimizer and price downloader, preserved under corporate/ and investment/. Original visible outputs are in sources/; not capstone executions. The capstone passes relative EV downside into a hypothetical exposure-weighted annual VT stress: drag = exposure × max(0, 1 − downside EV/base EV), capped at 100% severity. This is an analyst scenario convention, not an estimated actual holding or annual stock return. The 1% default is illustrative. Portfolio search is on a 5% grid with 6.5% return and 3% reserve rules; SGOV alone is assumed eligible. The incomplete common-equity bridge is deliberately excluded from the interface.

## AI component
`ai_review.py::call_ai` requests an independent qualitative challenge; `guard` rejects invalid category/schema. Set GENAI_API_KEY, GENAI_BASE_URL and GENAI_MODEL in your local shell using [Purdue instructions](https://docs.rcac.purdue.edu/services/genai/api/). Never commit credentials. If API unavailable, copy exact displayed prompt, paste actual model output and independently verify/correct it, then download the record. AI never edits financial values. Unreviewed output is not evidence.

## Status
Draft research system; no live investment. Student must complete locked AI-off prediction BEFORE running selected changed-input test, independent AI review, cold run, video links/transcripts and final decision. See docs/validation-and-ai-use.md and docs/manifest.md.
