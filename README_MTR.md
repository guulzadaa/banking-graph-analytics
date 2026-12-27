# FinIG — Midterm Review (MTR)

Angular frontend + FastAPI REST API + SQLAlchemy/Alembic and PostgreSQL. Existing `prototype/`, `pa2/`, `docs/` and `diagrams/` remain unchanged. Local MTR prototype ran successfully on 27 December 2026; see mtr/docs/verification-results.md for measured results and remaining checks. The GitHub merged release still requires review and verification.

## Local setup (Windows PowerShell)

Install Python 3.12 or 3.13, Node.js 22 LTS, Chrome, and PostgreSQL 16 or Docker Desktop. Open the repository root. Do not upload passwords, real statements, `.env`, databases or `node_modules`.

**Terminal 1 — database and backend:**

```powershell
$env:FINIG_DB_PASSWORD = 'LocalDemoPassword123'
docker compose -f compose.mtr.yml up -d
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DATABASE_URL = 'postgresql+psycopg://finig:LocalDemoPassword123@localhost:5432/finig'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

With native PostgreSQL, create role `finig` and database `finig` owned by that role; use your actual password in DATABASE_URL. If Docker is unavailable, a temporary SQLite-only demonstration can use `sqlite:///./finig-local.db`, but do not claim PostgreSQL verified. Set DATABASE_URL before migration and server. Verify http://127.0.0.1:8000/api/health and http://127.0.0.1:8000/docs.

**Terminal 2 — frontend:**

```powershell
cd frontend
npm install
npm start
```

Open http://localhost:4200. Register a synthetic user, add account, create/edit/delete a transaction, filter records and check Overview. In Statement imports select `backend/tests/fixtures/valid.pdf`; then select `unsupported.pdf` or `encrypted.pdf` and confirm rejection. Preview does not save records. Only synthetic FinIG layout is supported; actual Kaspi/Halyk/Freedom layouts, duplicate review, transfer reconciliation, graph and real AI are later milestones.

### Google sign-in
Create or use an authorized Google OAuth web client and add `http://localhost:4200` as an authorized JavaScript origin. In the backend terminal before starting Uvicorn set `$env:GOOGLE_CLIENT_ID = 'YOUR_CLIENT_ID.apps.googleusercontent.com'`. Restart server and frontend page. Use a separate authorized test account. Verify successful login and reject invalid credentials. Never commit a client secret. Google flow is unverified until this test is run.

### Tests (fresh terminals)

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
# Optional output for evidence:
.\.venv\Scripts\python.exe -m pytest -v 2>&1 | Tee-Object ../mtr/backend-test-results.txt
```
```powershell
cd frontend
npm run build
npm test
```
Backend API tests use a separate in-memory SQLite database. Verify PostgreSQL separately: add a record in the actual PostgreSQL-backed app, restart Uvicorn, log in again, and confirm the same record. Verify a second user cannot list or mutate the first user's records. See `mtr/docs/demo-and-evidence.md`.

## Submission
See `mtr/docs/` for contract, risk, metrics, AI use and demo. Actual results/issue IDs must be completed by the team before tagging. MTR official Moodle deadline provided: 27 December 2026 23:59; 4 January 2027 issue due date is an internal plan, not an extension. Tag `mtr` only after the final merge and verification.

Browser smoke test (both servers running; from repository root):
```powershell
python -m pip install selenium
python mtr/tests/browser_smoke.py
```


