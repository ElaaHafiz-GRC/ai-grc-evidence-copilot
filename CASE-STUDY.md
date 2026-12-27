# Evidence research desk

## Business question

Which payroll retention term can an auditor rely on when approved sources disagree?

## Walkthrough

Search payroll encryption and inspect the cited passage. Ask for payroll log retention and compare the two terms. Move freshness to 2031, then back to 2026. Escalate the conflict and export the memo.

## Decision logic

After stopword removal every distinct query term must occur in one eligible passage. Sum rarity weights multiplied by 1 + log term frequency and divide by the square root of 5 plus passage length. Return at most five hits. Fixed evaluation queries outside the corpus check six first-ranked citations and five refusals. Dates and contradiction are separate checks.

## Challenge the conclusion

English lexical retrieval over ten seed records and 102 structured illustrations. No LLM, semantic inference or OCR. Conflict detection uses curated policy families. Simple instruction filters are incomplete. Approval is simulated. In local Registers import trusted synthetic text, Markdown or a text PDF up to 500 KB, ten pages and 6,000 characters. Parser limits cannot guarantee safety for hostile files. The evaluation is small and author-designed.

## References

[NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) provides governance context. The retrieval algorithm is original.

References identify relevant subject matter. The policy thresholds, scoring weights, record associations and scenarios are original illustrations. They do not constitute framework equivalence or an assurance opinion.

## Reproduce

Run the [setup and tests](README.md). [Workspace implementation](workspace.tsx) · [Persistent register logic](domain.py) · [Scenario assertions](scenario_test.py) · [Example deliverable](case-report.pdf)
