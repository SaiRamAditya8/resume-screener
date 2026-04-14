# Resume Screener

An AI-powered resume screening pipeline built with FastAPI and the Anthropic API.
Parses resumes, extracts structured candidate profiles, decomposes job descriptions
into weighted rubrics, scores candidates against each criterion, and returns a ranked
shortlist — all with PII stripped before scoring to reduce unconscious bias.

## Architecture

```
Upload Resume ──► Parser ──► PII Stripper ──► Extractor ──► DB
                                                               │
Submit JD ──────────────────────────────► JD Decomposer ──► DB
                                                               │
GET /rank/{jd_id} ◄────────────────── Ranker ◄── Scorer ◄────┘
```

| Module | Responsibility |
|---|---|
| `app/parser.py` | PDF / DOCX / text → plain text |
| `app/pii_stripper.py` | Remove names, emails, phones, addresses |
| `app/extractor.py` | Plain text → structured `ResumeData` |
| `app/jd_decomposer.py` | Raw JD → `JDRubric` with weighted criteria |
| `app/scorer.py` | `ResumeData` × `JDRubric` → `ScoringResult` |
| `app/ranker.py` | Collection of `ScoringResult` → ordered shortlist |
| `app/db.py` | Async CRUD for candidates, JDs, scores |
| `mock_orc/main.py` | Stub OCR service for scanned PDFs |
| `scripts/bias_audit.py` | Post-hoc fairness analysis on scoring results |

## Quick Start

```bash
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

docker compose up --build
```

The API will be available at `http://localhost:8000`.
Interactive docs: `http://localhost:8000/docs`.

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Bias Audit

```bash
python scripts/bias_audit.py --jd-id <uuid> --output report.json
```

Flags any proxy attributes where the adverse impact ratio falls below the
four-fifths (0.8) threshold and prints recommendations.
