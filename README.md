# BubbleLens AI

> **See the signals. Understand the risks. Test the scenarios.**

**BubbleLens AI — AI Industry Financial Risk Intelligence & Early-Warning Observatory** transforms fragmented financial signals into an explainable, interactive intelligence system for understanding AI industry risk.

---

## Product Stance & Thesis

Capital expenditure across AI semiconductors, hyperscale cloud clusters, and specialized GPU data centers has scaled dramatically relative to near-term enterprise AI software revenue, accompanied by circular vendor/equity-compute commitments and asset-backed credit structures.

**Crucially, BubbleLens AI does not assert that an AI bubble exists and never predicts market crashes or timing.** All composite and entity-level scores are deterministic analytical risk indicators—accompanied by bull/mitigating counter-interpretations and explicit uncertainty bands—intended for structured research and student-competition demonstration, not investment advice.

---

## Core Features (8 Interactive Views)

1. **Overview (`/`)**: Composite Risk Gauge with uncertainty band (`score (±band)`), 5-dimension KPI cards, Recharts visualizations (dimension bar, historical illustrative trend, company comparison, CapEx vs. revenue growth), rule-based executive synthesis (bull & bear), top 3 risk & mitigating signals, recent news, and research highlights.
2. **Risk Radar (`/radar`)**: 5-dimension radar chart, weighted breakdown, and interactive indicator table with confidence ratings, counter-interpretations, and slide-over detail drawer.
3. **Circular Financing Graph (`/graph`)**: Hand-built interactive SVG network across 14 entities and 5 relationship types with Tarjan strongly-connected-components cycle highlighting, edge-type filters, entity search, hover tooltips, and mobile horizontal scroll.
4. **AI News Intelligence (`/news`)**: Searchable and filterable feed with key claims, supporting evidence, provenance badges, and demo AI-assisted summaries.
5. **Company Analysis (`/companies`)**: Searchable/filterable table of 8 AI ecosystem companies (`NVIDIA`, `Microsoft`, `Alphabet`, `Amazon`, `Meta`, `Oracle`, `OpenAI`, `CoreWeave`), side-by-side comparison (up to 3 entities), detail panel, and CSV export.
6. **Scenario Simulator (`/simulator`)**: Deterministic stress-test engine with 5 parameter sliders, presets (`Optimistic Growth`, `Base Case`, `Investment Slowdown`), before/after comparison, one-way sensitivity chart, plain-English driver explanation, `localStorage` persistence, and CSV export.
7. **Ask BubbleLens (`/ask`)**: Zero-API local TF-IDF/BM25 retrieval over `src/data/researchSources.json` aware of active simulator assumptions, structured into *Facts from sources*, *Interpretation*, and *Hypothetical assumptions*, returning `"The available sources do not establish this claim."` for unsupported queries.
8. **Methodology & Sources (`/methodology`)**: Live-rendered weights, normalization bounds, and formulas exported directly from `src/lib/riskEngine.ts`, data-status definitions, full source table, and Phase 2 architecture roadmap.

---

## Data-Provenance Rules

- Every company record, indicator, relationship, news item, historical point, and research summary includes `dataStatus` (`"verified" | "illustrative" | "unavailable"`), `sourceName`, `sourceUrl`, and `asOf`.
- All numeric company metrics and ecosystem relationships in this zero-backend release are labeled **`illustrative`** (`"Illustrative sample — not company-reported"`) with `sourceUrl: ""`.
- Composite calculations display an **`Includes illustrative inputs`** indicator and a deterministic uncertainty band (`±2` base + up to `±7` scaled by non-verified input share).
- See [`data/VERIFY.md`](./data/VERIFY.md) for the exact SEC filing (`10-K`, `10-Q`, `S-1`, `8-K`) verification checklist required to upgrade statuses from `"illustrative"` to `"verified"`.

---

## Local Development, Testing & Build

Requires **Node.js 18+** and **npm**. Zero API keys or backend services are needed.

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Run strict TypeScript typecheck
npm run typecheck

# Run Vitest unit tests
npm test

# Build and prepare static ./deploy folder
npm run deploy:prep
```

---

## Embarko Static Deployment Steps

1. Run `npm run deploy:prep` locally. This executes `tsc -b && vite build` (with `base: './'`) and runs `scripts/prepare-deploy.mjs` to recreate `./deploy` with `./dist` contents and verify relative `./assets/` paths in `deploy/index.html`.
2. Open Embarko and create or select a **Static Site** deployment.
3. Upload the **contents of `./deploy`** so that `index.html` is placed at the **top level** of the deployed root (not nested inside a `deploy/` subfolder).
4. Because the app uses `HashRouter`, all 8 routes (`/#/radar`, `/#/simulator`, etc.) resolve cleanly on static hosting without custom rewrite rules.

---

## Known Limitations (Phase 1)

- **Illustrative static data**: No live SEC EDGAR, market-price, or news APIs are connected; figures are static illustrative samples.
- **Private company visibility**: Entities such as OpenAI do not publish full quarterly SEC filings, widening uncertainty.
- **Local lexical retrieval**: *Ask BubbleLens* uses deterministic BM25/TF-IDF matching rather than a generative language model.

---

## Phase 2 Backend & AI Assistant (`backend/`)

BubbleLens AI includes a FastAPI backend in `backend/` supporting `/health`, `POST /api/ask`, `GET /api/news`, and `GET /api/filings`.

- **Zero frontend secrets**: LLM provider keys live exclusively in `backend/.env`.
- **Automatic fallback**: If `VITE_API_BASE_URL` is unset or the backend is offline, **Ask BubbleLens** automatically runs deterministic local BM25 retrieval so the static `./deploy` bundle always works.

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Add your LLM_API_KEY (OpenAI, Gemini, or OpenAI-compatible)
uvicorn main:app --reload --port 8000
```

Run backend tests:
```bash
pytest backend/tests
```
