# Local Setup

## Backend

From the repository root:

```powershell
cd backend
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run-dev.ps1
```

API docs: http://127.0.0.1:8000/docs

The default `.env` uses SQLite at `backend/applypilot.db`, so Postgres and Redis
are optional for the local MVP.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

Dashboard: http://localhost:3000

## First-Run Flow

1. Create an account on `/login`.
2. Save a candidate profile on `/dashboard`.
3. Import a job on `/jobs`.
4. Track the job from the job table.
5. Generate resume or cover-letter drafts on `/documents`.
6. Review event history on `/audit`.

## Verification

```powershell
cd backend
$env:PYTHONHOME="$env:LOCALAPPDATA\Programs\Python\Python314"
.\.venv\Scripts\python.exe -m pytest
```

```powershell
cd frontend
npm run build
```
