# Validation and AI use — working record
AI announcement: ChatGPT assisted with implementation and draft documentation on Dec 7, 2026. I must independently review the final analysis and decision. Education, not investment advice.

## Evidence and limits
- Corporate: FY2026 opening balance sheet, forecast FY2027–31, USD millions. See inherited outputs and original repository. Accounting ties do not verify source normalization. NCI/lease bridge and WACC remain open; use EV only.
- Investment: original Yahoo adjusted close window Oct 2021–Oct 2026; 60 or 36 monthly returns. Default offline estimates are synthetic. No historical vendor vintage guarantee.
- Interface: dimensionless relative EV downside times hypothetical dimensionless exposure becomes an explicitly assumed annual return haircut. It is not an empirical mapping. No ticker conflation or equity-price proxy used.

## Tests
Run `python -m unittest -v test_engine`. Tests cover zero exposure identity, haircut arithmetic, no eligible reserves, WACC monotonicity and invalid discount boundary, and malformed AI output. These are authored tests, not claimed executed here. Cross-component failure: change SGOV eligibility to false; portfolio must fail while corporate EV remains unchanged. This tests contradictory approval, not shared data provenance. Record actual outputs after execution.

## Locked Changed-Input Record — NOT COMPLETE
See locked-prediction.md for the AI-assisted pre-run prediction, under reported updated permission. Published instructions differ; confirm permission. Record immutable commit, command, outputs, discrepancy and decision after execution; do not claim a human-only prediction.

## AI challenge — NOT COMPLETE
ChatGPT drafted code/documentation. Actual in-app GenAI call or permitted manual protocol remains pending. Save exact prompt, raw response, tool/model/date, guard verdict, independent source/check and student correction/disposition. Schema guard is not a truth check. Do not mark verified until done.

## Failure budget
1. Source vintage/normalization: compare filing and frozen prices; defer on unresolved mismatch.
2. Exposure mapping: verify fund holdings and stress convention; no live use if unverified.
3. Mandate stability: both windows and reserve policy; halt pilot on infeasibility.

Cold run: pending; record environment, command, first failure and resolution. Record actual test output and scenario JSON in outputs/ before submission.

## AI use register
Dec 7 and Dec 9, 2026 — ChatGPT (GPT-6.2; exact deployment revision not exposed): integrated code, authored tests and documentation, added frozen snapshot and benchmarks, and proposed a 50 bp sensitivity buffer. Key request: compare Project 2 grading deductions to capstone and correct them. Kept the transparent grid search; changed live download to frozen snapshot; rejected treating modeled PASS as full compliance. Code execution, independent second-model output and personal reflection are not yet evidenced. Use identical exported prompt in a separate AI system, record exact output/model/date and compare claims against code and sources. Do not invent a second response or personal verification.

## Mandate evidence update
ChatGPT GPT-6.2 implemented evidence imports, issuer aggregation, cumulative turnover, liquidity weighting and complete-calendar-year reserve history. Test fixtures are explicitly synthetic known-answer checks, not actual holdings. Actual source files and executed tests remain to be supplied; no certification claimed. See mandate-evidence.md.

## December 10 valuation update
ChatGPT GPT-6.2 (deployment revision not exposed) checked FY2026 SEC balance sheet, 10-K shares and Damodaran January 2026 industry data, implemented conditional bridge and authored tests. See [WACC](wacc-justification.md) and [bridge](equity-reconciliation.md). Kept EV-only stress and original reverse DCF; rejected treating carrying NCI and unresolved lease cash flows as verified fair value. Student must independently check sources, run tests and save output. No student verification or test execution claimed.

Dec 10 — ChatGPT GPT-6.2 added continuous convex minimum-variance optimization with LP feasibility, independent 1% grid and final evidence rechecks. Known-answer tests authored but execution not confirmed; no actual holdings or turnover evidence added. See full-optimization.md.
