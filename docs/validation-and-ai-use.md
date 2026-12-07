# Validation and AI use — working record
AI announcement: ChatGPT assisted with implementation and draft documentation on Dec 7, 2026. Student owns final verification and decision. Education, not investment advice.

## Evidence and limits
- Corporate: FY2026 opening balance sheet, forecast FY2027–31, USD millions. See inherited outputs and original repository. Accounting ties do not verify source normalization. NCI/lease bridge and WACC remain open; use EV only.
- Investment: original Yahoo adjusted close window Oct 2021–Oct 2026; 60 or 36 monthly returns. Default offline estimates are synthetic. No historical vendor vintage guarantee.
- Interface: dimensionless relative EV downside times hypothetical dimensionless exposure becomes an explicitly assumed annual return haircut. It is not an empirical mapping. No ticker conflation or equity-price proxy used.

## Tests
Run `python -m unittest -v test_engine`. Tests cover zero exposure identity, haircut arithmetic, no eligible reserves, WACC monotonicity and invalid discount boundary, and malformed AI output. These are authored tests, not claimed executed here. Cross-component failure: change SGOV eligibility to false; portfolio must fail while corporate EV remains unchanged. This tests contradictory approval, not shared data provenance. Record actual outputs after execution.

## Locked Changed-Input Record — NOT COMPLETE
Student: with AI closed, choose one input (e.g. WACC or exposure) and write old/new value with units, predicted corporate output direction, portfolio direction and decision effect in docs/locked-prediction.md. Commit/push BEFORE executing the selected changed case. Record immutable SHA, run command, actual output, differences, diagnosis and decision effect afterward. Do not backdate or reuse AI-authored predictions.

## AI challenge — NOT COMPLETE
ChatGPT drafted code/documentation. Actual in-app GenAI call or permitted manual protocol remains pending. Save exact prompt, raw response, tool/model/date, guard verdict, independent source/check and student correction/disposition. Schema guard is not a truth check. Do not mark verified until done.

## Failure budget
1. Source vintage/normalization: compare filing and frozen prices; defer on unresolved mismatch.
2. Exposure mapping: verify fund holdings and stress convention; no live use if unverified.
3. Mandate stability: both windows and reserve policy; halt pilot on infeasibility.

Cold run: pending; record environment, command, first failure and resolution. Record actual test output and scenario JSON in outputs/ before submission.
