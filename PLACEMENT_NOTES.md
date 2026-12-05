# DocSure Placement Notes

Use these notes to explain DocSure clearly in placements, interviews, and portfolio discussions.

---

## 1. Project in one sentence

**DocSure is a regulated-document intelligence platform that extracts structured fields from documents with local AI, calculates confidence, routes uncertain results to human reviewers, enforces tenant and role boundaries, and creates an audit trail.**

## 2. The business problem

Organizations in regulated industries receive many documents such as invoices, claims, health records, and compliance forms. People must manually read the documents and enter fields into another system.

Automation can help, but automatic extraction is risky. A wrong customer name, amount, or date could affect a financial or compliance decision. The system therefore needs:

- reliable document ingestion;
- field extraction;
- confidence scoring;
- mandatory human review when confidence is low;
- tenant isolation;
- a record of who did what and when.

DocSure demonstrates this workflow with synthetic documents and local AI.

## 3. What makes this a “regulated AI” project?

Regulated workflows need more than an AI model. They need controls around the model.

DocSure includes these controls:

| Requirement | DocSure approach |
| --- | --- |
| Extraction accuracy | Calculate a confidence score from expected fields. |
| Human accountability | Route low-confidence results to a reviewer. |
| Access boundaries | Scope records by tenant and limit review actions by role. |
| Traceability | Write audit events for upload, extraction, and review. |
| Safe model use | Treat AI output as a suggestion, not unquestioned truth. |
| Operational readiness | Include Docker, CI, security notes, and a runbook. |

## 4. Main features

- Upload synthetic PDF or TXT documents.
- Read text from PDFs using PyMuPDF.
- Extract document type, number, name, date, amount, and summary.
- Run local structured extraction through Ollama and Qwen 2.5.
- Use safe regex-based fallback extraction when Ollama is unavailable.
- Assign confidence and route uncertain results to a review queue.
- Allow a reviewer to correct extracted JSON fields and save a decision.
- Enforce demo tenant boundaries.
- Record actions in an audit log.
- Package the app with Docker Compose and provide a Helm scaffold.

## 5. Technology stack

| Technology | What it does | Why it was selected |
| --- | --- | --- |
| Python | Main language | Strong ecosystem for APIs, automation, and AI integration. |
| FastAPI | Backend API | Typed endpoints, Pydantic validation, and interactive documentation. |
| Streamlit | Reviewer dashboard | Quickly builds an internal reviewer workflow. |
| SQLite | Local demo data store | No separate server required for a self-contained MVP. |
| PyMuPDF | PDF text extraction | Reads text from text-based PDF documents. |
| Ollama + Qwen 2.5 | Local structured extraction | Free local model and no cloud API dependency. |
| Docker Compose | Local container deployment | Reproducible local setup. |
| Helm | Kubernetes deployment scaffold | Demonstrates deployable architecture thinking. |
| GitHub Actions | Basic CI check | Checks Python syntax on pushes and pull requests. |

## 6. Architecture

```text
Analyst or reviewer
        │
        ▼
Streamlit dashboard
        │ HTTP requests
        ▼
FastAPI backend
   ├── tenant and role checks
   ├── PDF/TXT text extraction
   ├── Ollama structured extraction
   ├── confidence scoring rules
   ├── reviewer workflow
   ├── SQLite document storage
   └── audit-event storage
```

### Interview explanation

> The Streamlit dashboard is the reviewer interface. The FastAPI backend owns security checks, extraction, confidence rules, review decisions, and audit events. Keeping these controls in the backend is important because a user should not be able to bypass them by editing the UI.

## 7. Project files

| File/folder | Purpose |
| --- | --- |
| `api.py` | API routes, tenant/role checks, file upload, AI extraction, confidence policy, and review endpoints. |
| `database.py` | SQLite schema and functions for users, documents, reviews, and audit events. |
| `dashboard.py` | Streamlit user interface. |
| `sample_invoice.txt` | Synthetic high-confidence demo document. |
| `sample_low_confidence_invoice.txt` | Synthetic document intentionally missing fields. |
| `Dockerfile` | Container image definition. |
| `docker-compose.yml` | Runs the API and dashboard locally in containers. |
| `docs/SECURITY.md` | Security boundaries and production requirements. |
| `docs/RUNBOOK.md` | Startup, troubleshooting, and incident-response notes. |
| `deploy/helm/docsure` | Kubernetes Helm scaffold. |
| `.github/workflows/ci.yml` | Basic syntax-check workflow. |

## 8. Document ingestion

The API accepts `.pdf` and `.txt` files up to 5 MB.

### PDF processing

PyMuPDF reads text directly from a PDF. This works for **text PDFs** where the PDF contains selectable text.

### Important current limit: OCR

Scanned documents are images inside a PDF. They need Optical Character Recognition (OCR) before text can be extracted. OCR is not implemented in this MVP.

### Honest interview answer

> I first built a reliable workflow for text PDFs and TXT files. For scanned documents, I would add an OCR stage, measure OCR confidence separately, and retain page-level evidence so reviewers can verify the extracted value against the original image.

## 9. Structured extraction with local AI

DocSure asks the local Ollama model to return a structured JSON object:

```text
document_type
document_number
subject_name
document_date
amount
summary
```

The prompt instructs the model not to invent missing values. The API validates the returned result using a Pydantic model.

### Why structured output?

Free text is hard for other software to use safely. Structured JSON lets the application validate fields, calculate confidence, display them in a reviewer UI, and store them consistently.

### Fallback

If Ollama is unavailable, the app uses deterministic regular-expression rules to identify obvious labels such as `Invoice Number`, `Customer`, `Date`, and `Total`.

This is an important resilience design: the workflow does not completely fail when local AI is unavailable.

## 10. Confidence scoring and review policy

DocSure checks whether key fields are present:

- document number;
- subject/customer name;
- document date;
- amount.

It combines field presence, recognized document type, and AI availability into a simple confidence score. Documents below **85%** receive the status `requires_review`.

### Source warning rule

If the document text contains **“pending verification”**, the confidence cannot rise above the automatic-acceptance threshold. This prevents a model-created value from overriding an explicit warning in the source document.

### Why this is useful

AI confidence alone is not fully trustworthy. The application combines model output with deterministic business rules and requires review when the source suggests uncertainty.

## 11. Human review workflow

```text
Document uploaded
  → fields extracted
  → confidence calculated
  → low-confidence document enters review queue
  → reviewer checks/corrects fields
  → reviewer approves or requests changes
  → audit event recorded
```

The reviewer can edit the JSON fields before choosing:

- `approved`
- `needs_changes`

This is a human-in-the-loop workflow. The reviewer, not the model, is responsible for accepting uncertain information.

## 12. Multi-tenancy

**Multi-tenancy** means one platform serves multiple customers while keeping their data separate.

DocSure has two synthetic tenants:

- `northstar-health`
- `harbor-clinic`

Every user and document has a `tenant_id`. When the API loads or updates a document, it queries using the active user’s tenant ID. A document from one tenant is not returned to a user from another tenant.

### Important MVP limitation

The dashboard’s identity selector is for demonstration only. In production, the tenant and role must come from a verified SSO/OIDC token. A browser user must never be allowed to choose their own tenant ID.

## 13. Roles and permissions

| Role | Permissions in the MVP |
| --- | --- |
| Analyst | Upload documents and view only documents from their tenant. |
| Reviewer | Analyst permissions plus access to review queue, review decisions, and audit log. |
| Admin | Same review permissions in this demo; production would add tenant administration. |

The backend checks roles before review-queue, review-decision, and audit-log endpoints. This is stronger than hiding a button in the UI because API calls are still protected.

## 14. Audit logging and observability

DocSure creates audit events for:

- document uploaded;
- fields extracted;
- document reviewed.

Each event stores:

- event ID;
- timestamp;
- tenant ID;
- actor ID;
- document ID;
- event type;
- safe event details.

### Why audit logs matter

Audit logs answer questions such as:

- Who uploaded this document?
- Was AI used or fallback rules used?
- Why did the document require review?
- Which reviewer approved it?

### Production improvement

The MVP stores audit events in SQLite. A production system should use durable append-only storage, retention policies, monitoring, and restricted audit access.

## 15. API endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Confirms the API is running. |
| `GET /users` | Lists demo identities for the local dashboard. |
| `POST /documents/upload` | Uploads and extracts a document. |
| `GET /documents` | Lists documents for the active tenant. |
| `GET /documents/{document_id}` | Gets a tenant-scoped document detail. |
| `GET /review-queue` | Gets low-confidence documents for reviewer/admin roles. |
| `POST /documents/{document_id}/review` | Saves a reviewer decision. |
| `GET /audit-log` | Returns audit events for reviewer/admin roles. |

Interactive API documentation:

```text
http://127.0.0.1:8002/docs
```

## 16. Local run commands

Start the API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --reload --port 8002
```

Start the dashboard in another terminal:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard.py --server.port 8503
```

Open:

```text
Dashboard: http://localhost:8503
API docs:  http://127.0.0.1:8002/docs
```

## 17. Docker, Kubernetes, CI, and operations

### Docker Compose

`docker-compose.yml` runs the API and dashboard as containers. The database file is stored in a named Docker volume. The API container connects to local Ollama through `host.docker.internal` when using Docker Desktop.

```powershell
docker compose up --build
```

### Helm

The Helm chart in `deploy/helm/docsure` is a learning scaffold. It shows API and dashboard deployments and services.

The chart deliberately uses temporary `emptyDir` storage, so it is not production ready. Production would replace this with managed PostgreSQL or another durable database.

### CI

GitHub Actions runs `python -m compileall` on API, database, and dashboard files. This is a basic first quality gate. A mature pipeline would add unit tests, dependency scanning, container scanning, and deployment checks.

### Runbook

`docs/RUNBOOK.md` describes startup steps, common failures, production signals, and a basic incident response outline.

## 18. Security notes

The MVP demonstrates safety concepts but is not a certified system. The key production improvements are:

- SSO/OIDC authentication and token validation;
- server-enforced RBAC;
- managed database with encryption and backups;
- secret manager and key rotation;
- malware scanning and document-content checks;
- data retention/deletion rules;
- immutable audit storage;
- monitoring, alerts, threat modeling, and security review.

Never upload real protected data to this demo.

## 19. Two-minute demo script

> This is DocSure, a regulated document-intelligence platform. Teams often need to extract fields from documents, but incorrect automatic extraction can create compliance and operational risk. In this demo, I sign in as a tenant-scoped analyst and upload a synthetic invoice. The FastAPI backend reads the text, asks a local Ollama model for structured fields, and calculates a confidence score. A complete document can proceed normally. Next, I upload a document with missing information and the text “pending verification.” The system routes it to the human-review queue rather than accepting model output automatically. I switch to a reviewer role, inspect or correct the extracted fields, save a decision, and show the audit log. The project demonstrates local AI extraction, confidence-based review, tenant isolation, role controls, auditability, Docker packaging, and deployment documentation.

## 20. Common interview questions and answers

### Q: Why is human review needed if AI extracts fields?

**Answer:** In regulated workflows, mistakes can affect finance, compliance, or customer outcomes. Confidence is a signal, not a guarantee. Low-confidence or source-warning documents go to a reviewer so a person remains accountable.

### Q: How did you prevent an AI hallucination from being automatically accepted?

**Answer:** The model is instructed not to invent fields, but I do not rely on the instruction alone. The backend calculates confidence and has deterministic source rules. For example, “pending verification” prevents automatic acceptance even if the model fills in values.

### Q: What is multi-tenancy?

**Answer:** It means serving multiple customers on the same platform while keeping their data separated. In DocSure, each user and document has a tenant ID, and backend queries filter by that ID.

### Q: Is the user selector secure authentication?

**Answer:** No. It is a local-demo substitute for SSO so I can demonstrate roles and tenant scoping. Production would derive identity, role, and tenant from verified login tokens.

### Q: What is OCR, and is it implemented?

**Answer:** OCR converts images of text into machine-readable text. This MVP supports text-based PDFs and TXT files. I would add OCR for scanned documents and track OCR confidence separately.

### Q: Why use local Ollama rather than a cloud API?

**Answer:** It keeps the portfolio demo free to run and avoids sending synthetic documents to a cloud provider. In production, model selection would depend on security, accuracy, latency, and governance requirements.

### Q: How would you productionize DocSure?

**Answer:** I would add verified SSO, RBAC, managed encrypted storage, real OCR, field-level provenance, durable audit logs, monitoring, backups, secret management, automated tests, document malware scanning, and compliance review.

### Q: What does the Helm chart prove?

**Answer:** It shows that I considered how the API and dashboard could run in Kubernetes. I clearly document that it is only a scaffold and that durable storage, ingress, resource limits, secrets, and production security controls still need to be added.

## 21. Keywords to know

| Term | Meaning |
| --- | --- |
| OCR | Optical Character Recognition: converts images of text into text data. |
| Structured extraction | Converting document information into named fields such as amount and date. |
| Confidence score | A number estimating whether an extraction has enough evidence to proceed. |
| Human in the loop | A human reviews/approves important AI-assisted outcomes. |
| Multi-tenancy | Keeping each customer’s data separated on a shared platform. |
| RBAC | Role-Based Access Control: permissions depend on role. |
| SSO | Single Sign-On: verified organization login. |
| Audit log | Timestamped record of actions and decisions. |
| Container | A packaged application runtime, often run by Docker. |
| Helm | A Kubernetes package/deployment template system. |
| CI | Continuous Integration: automated checks on code changes. |
| Runbook | Operational instructions for running and troubleshooting a system. |
| Pydantic | Python library used to validate structured request/model data. |

---

## Final revision checklist

Before an interview, make sure you can explain:

- Why document extraction is risky in regulated domains.
- The flow from upload to AI extraction to reviewer decision.
- Why confidence and source rules are both needed.
- The difference between demo tenant selection and real SSO.
- How role checks are enforced in the backend.
- The difference between text-PDF extraction and OCR.
- What the Docker, Helm, CI, security, and runbook files show.
- Two limitations and two realistic production improvements.
