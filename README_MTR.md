# FinIG — Midterm Review (MTR)

FinIG is a web service for analyzing banking operations with
graph analytics and an intelligent chat assistant.

The MTR prototype uses Angular, FastAPI REST API,
SQLAlchemy, Alembic and PostgreSQL.

The local MTR prototype was successfully demonstrated on
27 December 2026.

## Implemented Features

- Email and password authentication
- Personal accounts and wallets
- Manual transaction management
- Transaction search, filtering and sorting
- Financial overview and expense categories
- Synthetic PDF statement validation and preview
- User data isolation
- Frontend and backend automated tests

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Angular, TypeScript |
| Backend | FastAPI, Python |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| PDF processing | pdfplumber, pypdf |
| Frontend testing | Jasmine, Karma |
| Backend testing | pytest |
| Project management | YouTrack |
| Version control | GitHub |

## Local Setup (Windows PowerShell)

Install Python 3.12 or 3.13, Node.js, Chrome and
PostgreSQL 16 or Docker Desktop.

The demonstrated environment used Python 3.13,
Node.js 24.14.0 and PostgreSQL 16.16.

Open the repository root before running the commands.

### Terminal 1 — Database and Backend

If using Docker, set your own local database password:

```powershell
$env:FINIG_DB_PASSWORD = 'YOUR_LOCAL_PASSWORD'
docker compose -f compose.mtr.yml up -d
```

If using native PostgreSQL, create the `finig` database
and its database user instead.

Then install the backend dependencies:

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Configure the database connection using your own credentials:

```powershell
$env:DATABASE_URL = 'postgresql+psycopg://finig:YOUR_LOCAL_PASSWORD@localhost:5432/finig'
```

Use a URL-encoded password if it contains special characters.

Run database migrations and start the backend:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Backend endpoints:

- API: http://127.0.0.1:8000
- Health check: http://127.0.0.1:8000/api/health
- Swagger documentation: http://127.0.0.1:8000/docs

A temporary SQLite database may be used for local testing:

```powershell
$env:DATABASE_URL = 'sqlite:///./finig-local.db'
```

SQLite testing does not replace PostgreSQL verification.

### Terminal 2 — Frontend

Open a separate terminal from the repository root:

```powershell
cd frontend
npm.cmd install
npm.cmd start
```

Open the application:

http://localhost:4200

## Prototype Demonstration

1. Register a synthetic test user and log in.
2. Create personal accounts and wallets.
3. Add, edit and delete manual transactions.
4. Search and filter transactions.
5. Review income, expenses and net cash flow.
6. Upload a synthetic PDF statement and validate its content.
7. Check the preview without saving imported records.
8. Log in as another user and verify data isolation.

Synthetic PDF fixtures are available in:

`backend/tests/fixtures/`

Use `valid.pdf` for successful preview testing and
`unsupported.pdf` or `encrypted.pdf` for rejection testing.

## Google Sign-in

Google authentication requires an authorized OAuth web client.

Configure `http://localhost:4200` as an authorized JavaScript
origin in the Google OAuth client settings.

Set the client ID before starting the backend:

```powershell
$env:GOOGLE_CLIENT_ID = 'YOUR_CLIENT_ID.apps.googleusercontent.com'
```

Restart the backend and verify authentication with an
authorized test account.

Live Google authentication verification remains pending.

Never commit OAuth client secrets or database passwords.

## Automated Testing

### Backend

From the repository root:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Observed results:

- 27 tests passed
- 18 subtests passed
- 1 deprecation warning

Backend API tests use a separate SQLite test database.

### Frontend

From the repository root:

```powershell
cd frontend
npm.cmd test
npm.cmd run build
```

Observed results:

- 10 out of 10 frontend tests passed
- Production build completed successfully
- Initial bundle size: 330.93 kB

### End-to-End Testing

Start both frontend and backend servers first.

From the repository root:

```powershell
.\backend\.venv\Scripts\python.exe -m pip install selenium
.\backend\.venv\Scripts\python.exe docs/mtr/browser_smoke.py
```

The browser smoke test covers registration, accounts,
transaction management, filtering, PDF validation and logout.

Automated browser smoke test execution and PostgreSQL
persistence after a backend restart remain to be verified.

## MTR Documentation

All Midterm Review documentation is located in `docs/mtr/`.

| Document | Description |
|---|---|
| [API Contract](docs/mtr/api-contract.md) | REST API and security controls |
| [AI Use Statement](docs/mtr/ai-log.md) | AI assistance and key prompts |
| [Progress Metrics](docs/mtr/progress-metrics.md) | Project progress and performance |
| [Risk Register](docs/mtr/risk-register.md) | Risks and mitigation strategies |
| [Demo and Evidence](docs/mtr/demo-and-evidence.md) | Prototype demonstration plan |
| [Verification Results](docs/mtr/verification-results.md) | Observed test results |
| [Browser Smoke Test](docs/mtr/browser_smoke.py) | Automated E2E test script |
| [MTR Report](docs/mtr/MTR_Report.docx) | Midterm Review report |

## Current Limitations

The MTR prototype supports the synthetic FinIG PDF layout.

Actual Kaspi, Halyk and Freedom Bank statement layouts,
duplicate detection, internal transfer reconciliation,
advanced graph analytics and the intelligent chat assistant
are planned for subsequent milestones.

## Project Management

Task board:
https://banking-graph-analytics.youtrack.cloud/projects/BOA/issues

- BOA-18 — Frontend Development
- BOA-22 — Backend Development
- BOA-26 — System Integration and Testing
- BOA-29 — MTR Documentation and Project Management

## Team

Astana IT University

Software Engineering — SE-2410

- Gulzada Issa — Frontend Developer
- Inabat Medetkyzy — Backend Developer

Supervisor: Almas Myrzakhmetov

## Security and Data Privacy

Use synthetic test data only.

Do not commit:

- Database passwords
- OAuth secrets
- .env files
- Personal banking statements
- Local databases
- node_modules
- Python virtual environments

## MTR Submission

The MTR report and supporting documentation are available
in the repository.

The `mtr` tag must reference the reviewed and merged
Midterm Review prototype.
