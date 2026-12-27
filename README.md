# GRC evidence copilot

Search approved synthetic evidence with a local naive Bayes classifier, ranked passages, sentence citations and abstention for unsupported queries.

**ElaaHafiz-GRC** · Local portfolio lab with fictional Northstar Paper records. No certification or assurance opinion.

The [domain module](domain.py) contains the demonstration data and scoring or analysis rules.

![Running dashboard](dashboard.png)

## Demonstration
Ask “privileged access” to compare cited passages. Ask “backup annually” to see abstention. Paste a synthetic excerpt via Add record, map its control, approve it and repeat the query. Use literal:access to inspect occurrence counts across title, control and excerpt.

The local multinomial naive Bayes classifier learns token distributions per control from approved excerpts with equal priors and add-one smoothing. It ranks English passages using log likelihood plus term density. Every non-stopword must occur in the same sentence. Citations use source ID and sentence index. Literal mode preserves the prototype’s count and numeric tie break. Output is extractive. A keyword match cannot establish truth or resolve contradictory evidence.


Select an outcome bar to filter. Search includes record details. Export JSON includes filtered records and their revisions with portfolio-wide metrics. Print brief uses the visible dashboard.

## Run locally
Use Python 3.12+ in a fresh virtual environment and Node 22+ with npm. From this directory run

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn server:app --host 127.0.0.1 --port 8914
```

Open http://127.0.0.1:8914. SQLite seeds on first run. Set LAB_DB to a fresh file path for a separate demo.

## Verified results

Windows checks on application commit `5541aa9a` passed using a clean source archive.

| Check | Result |
| --- | --- |
| TypeScript and production build | Passed |
| pytest | 6 passed |
| Playwright Chromium | Passed at desktop and mobile viewport sizes |

Literal ranking, tie resolution, source citations and abstention are covered by [domain tests](test_domain.py), alongside [API tests](test_api.py) for input validation, persistence, stale edits and request origin checks. The browser run exercised editing, filtering, reload and export. The mobile check measured horizontal overflow at 390 pixels.

The test run emitted one Starlette deprecation warning about the HTTPX test client.

## Reproduce the checks
After building, run in this directory

```sh
python -m pytest -q
python -m playwright install chromium
python capture.py
```

The browser test writes desktop and [mobile](mobile.png) captures and edits only temporary data. Use a disposable LAB_DB for pytest if you want to avoid initializing the default file on import.

## Architecture
```mermaid
flowchart LR
  UI[React + TypeScript] -->|GET report| API[FastAPI]
  UI -->|POST records| API
  API --> Rules[domain.py]
  API -->|transaction| DB[(SQLite records and revisions)]
```

The domain schema drives form controls and server validation. Writes compare versions and recompute outcomes before commit. A failed validation rolls back both the record and revision. History uses UTC and is mutable by anyone with database access.

Single-user loopback only. No login or tenant isolation. Host checks, a custom write header, origin validation, a content security policy and parameterized SQL restrict the demo surface. Keep data synthetic, including exports. No external integrations or live enforcement.
