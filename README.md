# DocSure: invoice review with local AI

DocSure is a local demo for reviewing invoices supplied as text PDFs or TXT files. It extracts key invoice fields, applies an 85% confidence threshold, routes uncertain documents to a reviewer, scopes records by tenant, and records audit events.

> All users, tenants, invoices, and extracted fields are synthetic.

## Demo

![DocSure human-review queue](docs/demo/docsure-review-queue.png)

Add a real demo-video URL here after recording. A link is not invented when no recording exists.

## What it demonstrates

- Text PDF and TXT invoice intake.
- Local Ollama extraction with a predictable rules fallback.
- An 85% confidence threshold and reviewer workflow.
- Tenant scoping through `tenant_id`.
- Demo analyst, reviewer, and admin roles.
- Audit events for uploads, extraction, and reviews.
- Docker Compose, a Helm scaffold, an operations runbook, and security notes.

## Stack

FastAPI, Streamlit, SQLite, PyMuPDF, Ollama, Docker Compose, Helm scaffold, and pytest.

## Project layout

```
app/          API, SQLite storage, and dashboard
scripts/      extraction evaluation tool
sample_data/  invoice examples
tests/        pytest tests
docs/         runbook, security notes, and demo media
deploy/       Helm scaffold
```

## Start with Docker

```powershell
docker compose up --build
```

Dashboard: <http://localhost:8503>
API docs: <http://localhost:8002/docs>

Ollama is optional for extraction: if it is unavailable, DocSure uses its local rules fallback and keeps the review threshold in force.

## Demo workflow

1. Select **Asha Analyst** and upload `sample_data/sample_invoice.txt`.
2. Upload `sample_data/sample_low_confidence_invoice.txt` to send it to review.
3. Select **Ravi Reviewer**, correct fields if needed, and save a decision.
4. Inspect the audit log.

## Extraction evaluation

Evaluation run: **2026-12-06**. `scripts/evaluate_extraction.py` uses 30 synthetic invoice documents and measures four expected fields per document.

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_extraction.py
.\.venv\Scripts\python.exe -m pytest
```

Result: **120/120 expected fields matched (100.00%)** for the intentionally structured rules-based synthetic fixture set. This result does not claim accuracy on real invoices or free-form model output.

## Development

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.api:app --reload --port 8002
.\.venv\Scripts\python.exe -m streamlit run app/dashboard.py --server.port 8503
```

## Notes and limits

- This demo supports invoices only, using text PDF/TXT input.
- The role selector is a demo workflow control; it is not a sign-in system.
- SQLite, the Compose configuration, and the Helm files are local/demo scaffolding.
- The Compose storage and configuration must be hardened before a real deployment.

## Documentation

- [Security notes](docs/SECURITY.md)
- [Operations runbook](docs/RUNBOOK.md)
- [Helm scaffold](deploy/helm/docsure/README.md)
