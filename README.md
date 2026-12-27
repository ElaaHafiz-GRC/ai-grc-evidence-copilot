# AI GRC evidence copilot

**Can an analyst locate an approved source for a claim and explain when the evidence is insufficient?**

**[Live Demo](https://elaahafiz-grc.github.io/ai-grc-evidence-copilot/)** · [Offline HTML](docs/index.html) · [Example executive PDF](example.pdf) · [Mobile view](mobile.png) · [Original lab](README-v1.md)

Open the self-contained demo locally by downloading `docs/index.html` and opening it in a browser. GitHub file view displays source.

The public demo runs entirely in your browser with synthetic records. Review flags are temporary. Use the local FastAPI edition to edit source records and save revisions. The demo uses recorded example queries. Local mode supports document intake and free-text questions.

![Running application dashboard](dashboard.png)

## Case study

Northstar Paper is fictional. This exercise uses synthetic data to demonstrate a decision process.

**Skills demonstrated** — Document intake, human review, local classification, retrieval evaluation, citation tracing and abstention

Review the privileged access example and open the cited paragraph. Compare it with the unsupported deletion question. Locally, choose Add record and import a fictional UTF-8 .txt or .md file of up to 6,000 characters. Map it to a control and save. Inspect the new pending text, then approve it in a separate save. Rerun the query and verify the sentence before relying on it.

## Snapshot findings

Six of ten excerpts are approved. Two await review and two were rejected. Searching for deletion yields no supported passage despite a matching pending draft.

**Recommended next step** — Request the approved retention schedule from its owner. Never convert an unapproved proposal into an operational answer just because the wording matches.

These results describe the bundled synthetic exercise. Time-based values can change on local refresh or rebuild.

## Guided review

1. Use the summary and chart to identify the largest concentration. Select a nonempty bar to inspect its records.
2. Open a record, inspect the fields and set an analyst disposition. Close the detail pane. Export JSON to retain the full filtered selection with decisions.
3. Export the PDF to brief a stakeholder. It summarizes the portfolio and up to seven priority records from the selection. Reset the demo to clear the review.
4. For changes to the underlying records, run the local service below. Save a change and reopen the record to inspect revision history.

## How to interpret the metrics

The local model learns per-control token frequencies from approved sources. It uses equal class priors and add-one smoothing, then ranks sentences by log likelihood plus matching token density. Every non-stopword must occur together. Literal mode counts occurrences with numeric ID tie-breaking. The browser demo offers precomputed example queries only. Full-stack mode supports free queries. The separate evaluation in test_upgrade.py checks exact ordered source IDs on eight fixed prompts, including missing evidence. It is a regression benchmark, not a population accuracy estimate.

The analysis and demo fixtures are in [domain.py](domain.py). Reference material is provided for context. Local scoring choices and illustrative mappings have no official standing.

[NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) · [AICPA Trust Services Criteria](https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022)

The [Microsoft SOC 2 implementation catalog](https://learn.microsoft.com/en-us/azure/governance/policy/samples/soc-2) provides additional identifier context. The scenarios are original illustrations.

## Architecture

```mermaid
flowchart LR
  UI[React and TypeScript] --> API[FastAPI validation]
  API --> Rules[Python analysis]
  API --> DB[(SQLite and revisions)]
  Fixtures[Synthetic fixtures] --> Rules
  Rules --> Snapshot[Build-time snapshot]
  Snapshot --> Static[Isolated HTML demo]
```

The browser demo has no backend or network dependency. It uses a build-time snapshot. Review flags live in the current tab and disappear on reload. Reset clears those flags and filters. The full-stack edition supports validated edits, optimistic version checks, transactional revisions and recalculation. Review flags remain temporary in both editions. V2 defaults to `portfolio-v2.sqlite`, leaving the original database alone. Use a new LAB_DB path for a separate exercise. Do not reuse a V1 file.

## Installation

Use Python 3.12 in a fresh activated virtual environment and Node 24 or newer with npm. From the repository root run

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn server:app --host 127.0.0.1 --port 8914
```

Open http://127.0.0.1:8914. The build uses Python to generate the browser snapshot directly from the fixtures. It does not export your SQLite database.

## Tests and evidence

```sh
python -m pytest -q
python -m playwright install chromium
python capture.py
python verify_demo.py
```

Local Windows result — 17 passed, 1 warning in 3.11s. The Starlette test client emitted a deprecation warning. Both Chromium scripts passed. The local review also ran axe-core on the initial browser dashboard and parsed the downloaded PDF. The CI workflow repeats the build, pytest and browser scripts. [View GitHub Actions runs](https://github.com/ElaaHafiz-GRC/ai-grc-evidence-copilot/actions/workflows/verify.yml). Running the scripts regenerates screenshots and the PDF.

## Boundaries and authorship

The classifier cannot establish truth or interpret negation reliably. Text matching is English-oriented. No uploaded commands are executed. Approval is a manual status change without real user identity verification or separation of reviewers.

Synthetic, single-user loopback exercise only. No login, tenant isolation, tamper-proof history, live enforcement or assurance opinion. Keep sensitive information out of forms and downloads. PDF output uses a short ASCII summary. Use JSON for full text. The portfolio was developed with AI assistance for implementation, documentation, fixtures and testing. It represents a simulated case study and makes no claim of employment, audit authority or certification.
