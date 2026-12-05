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

`scripts/evaluate_extraction.py` evaluates local Ollama extraction on 42 synthetic invoices: 30 regular layouts and 12 messy, held-out layouts with reordered labels, alternate wording, omitted fields, or a `pending verification` warning. It measures four invoice fields and reports whether incorrect extractions are sent to human review below the 85% threshold.

Run the Ollama evaluation with the local Ollama service running:

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_extraction.py --require-ollama
```

Run the automated tests separately:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

The report records the provider and model name, field-level accuracy for regular and messy layouts, ten inspectable incorrect samples, review-routing counts, and average confidence for correct versus incorrect documents. Amounts, dates, and names are normalized before comparison so formatting-only differences do not count as extraction errors.

The December 6 baseline is superseded by this normalized, per-case report and should not be used as a headline metric. This is a small synthetic test set, not a claim about real-world invoice accuracy.

To compare an installed local model, set its name before running the same evaluation. The report keeps the model name with the results.

```powershell
$env:OLLAMA_MODEL = "your-installed-model-name"
.\.venv\Scripts\python.exe scripts\evaluate_extraction.py --require-ollama --output docs\extraction_evaluation_comparison.json
```

## Development

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.api:app --reload --port 8002
.\.venv\Scripts\python.exe -m streamlit run app/dashboard.py --server.port 8503
```

## Notes and limits

- This demo supports invoices only, using text PDF/TXT input.
- The analyst, reviewer, and admin selector represents demo roles; it is not a sign-in system or RBAC implementation.
- Tenant scoping is covered by a pytest test for documents and audit events.
- SQLite, the Compose configuration, and the Helm files are local/demo scaffolding.
- The Compose storage and configuration must be hardened before a real deployment.

## Documentation

- [Security notes](docs/SECURITY.md)
- [Operations runbook](docs/RUNBOOK.md)
- [Helm scaffold](deploy/helm/docsure/README.md)
