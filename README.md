# Zola Pay Automation Console

An MVP implementation of the AI-driven Robotic Process Automation (RPA) framework proposed in the thesis **"Digitizing Back Office Operations Through AI-Driven Robotic Process Automation"** (Kellen Karwitha Kinyua, MSc IT, Strathmore University).

The thesis proposes a lightweight, AI-integrated RPA framework for African SMEs in **digital financial services and logistics**, targeting back-office processes such as invoice/payment reconciliation and customer/document verification, measured against turnaround time, automation rate, accuracy, and cost reduction (Table 3.1).

This repository is a working demonstration of that framework: a real OCR → AI classification → field extraction → business-rules pipeline processing scanned documents for **Zola Pay**, a fictional pan-African merchant payments platform modelled on the business shape of firms like Cellulant or Flutterwave (merchant collections & payouts across multiple African markets). Every number on the dashboard is computed live from the database — nothing is hard-coded.

> See [`docs/THESIS_MAPPING.md`](docs/THESIS_MAPPING.md) for how each thesis objective and metric maps to a concrete feature, and [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) for a walkthrough script for a defense panel or a business-owner demo.

## What it does

Two back-office workflows, sharing one document-intake pipeline:

1. **Invoice & payment reconciliation** — a merchant invoice (PDF/image) is OCR'd, classified, has its fields extracted, then matched against a settlement ledger. Exact matches post automatically; mismatches or missing settlements route to a human review queue.
2. **KYC / onboarding verification** — a national ID or business permit is OCR'd and checked against completeness/expiry rules, with a risk level and approve/review decision.

A third document type (logistics waybills) is also classified and extracted, demonstrating the framework generalizes beyond the two primary workflows.

Every decision — automatic or human-resolved — is written to an **immutable audit log**, and the dashboard KPIs (turnaround time, automation rate, process accuracy, cost saved, staff hours redeployed) are computed directly from that data.

## How the "AI" works

Per the thesis's emphasis on **affordable, open-source tooling** for resource-constrained SMEs, everything runs fully locally with no external API keys and no per-call cost:

- **OCR**: [Tesseract](https://github.com/tesseract-ocr/tesseract) via `pytesseract`
- **Document classification**: a TF-IDF + Logistic Regression model (scikit-learn), trained on synthetic labelled document text (`backend/app/ml/`)
- **Field extraction**: transparent, auditable regex rules per document type — not a black-box LLM call, so every extracted field can be traced back to a specific pattern (important for a defense panel or a compliance review)
- **Matching / decisioning**: a rules engine (fuzzy merchant matching + tolerance-banded amount comparison for invoices; completeness/expiry checks for KYC)

## Architecture

```
React (Vite)  ─────HTTP/JSON────▶  FastAPI  ─────▶  SQLite
   :5173                            :8000              │
                                       │                │
                                       ▼                │
                          OCR → Classify → Extract      │
                                → Match/Validate         │
                                → Decide → Audit log ────┘
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full data model and design rationale.

## Project layout

```
backend/
  app/
    main.py            FastAPI app
    models.py           SQLAlchemy models
    routers/             API endpoints
    services/
      ocr.py              Tesseract wrapper
      classifier.py        loads/trains the document classifier
      extraction.py         regex field extraction
      matching.py            reconciliation + KYC rules engine
      metrics.py               dashboard KPI calculations
      pipeline.py                orchestrates the above end to end
    ml/                  classifier training data + trainer
  seed/                seeds a realistic day of Zola Pay activity
  tests/               pytest suite (41 tests)
frontend/
  src/
    pages/               Dashboard, Intake, Invoices, Kyc, AuditLog
    components/          KpiCard, StatusChip, DocumentRow, ...
    api/client.js         backend API client
    tests/               vitest suite (20 tests)
docs/
  ARCHITECTURE.md
  THESIS_MAPPING.md
  DEMO_SCRIPT.md
```

## Running it locally

### Prerequisites

- Python 3.12
- Node.js 20+
- [Tesseract OCR](https://tesseract-ocr.github.io/tessdoc/Installation.html) and [Poppler](https://poppler.freedesktop.org/) (for PDF support)

macOS:
```bash
brew install tesseract poppler
```
Debian/Ubuntu:
```bash
sudo apt-get install tesseract-ocr poppler-utils
```

### 1. Backend

```bash
cd backend
python3.12 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Seed a realistic day of activity (creates the SQLite DB, trains the
# classifier if needed, and runs ~90 synthetic documents through the real
# OCR/AI pipeline). Safe to re-run — it resets the DB each time.
python -m seed.seed_data

uvicorn app.main:app --reload --port 8000
```

The API is now live at http://localhost:8000 (interactive docs at `/docs`).

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### 3. Try it

- **Dashboard** — live KPIs and the exception queue
- **Document Intake** — drag a PDF/PNG/JPG in (invoice, ID, business permit, or waybill) and watch it get OCR'd, classified, and routed in real time
- **Invoice Reconciliation** / **KYC / Onboarding** — resolve an open exception and watch the KPIs update
- **Audit Log** — the full decision trail

## Running the tests

```bash
# Backend (41 tests: extraction accuracy, classifier accuracy, matching
# rules, KPI math, and full API + real-OCR pipeline integration tests)
cd backend && source venv/bin/activate && pytest

# Frontend (20 tests: components, status/label mapping, API client, page states)
cd frontend && npm test
```

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| Backend | FastAPI + SQLAlchemy + SQLite | Python has the strongest local OCR/ML ecosystem; SQLite needs zero setup for a localhost demo |
| OCR | Tesseract (`pytesseract`) | Free, offline, no API key |
| Classification | scikit-learn (TF-IDF + Logistic Regression) | Small, fast, fully inspectable — no GPU or external inference needed |
| Frontend | React (Vite) | Fast dev loop, no build-step ceremony for an MVP |
| Tests | pytest / vitest + React Testing Library | Standard, fast, no browser needed for either suite |

## License

MIT — see [`LICENSE`](LICENSE). Published openly per the thesis's Appendix F/H commitment to an open-source repository.
