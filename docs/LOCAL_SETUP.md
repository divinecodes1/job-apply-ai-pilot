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
6. Run local discovery on `/discovery`.
7. Prepare assisted form-completion and screening answers on `/automation`.
8. Scan pasted recruiter email text or draft follow-ups on `/follow-ups`.
9. Review event history on `/audit`.

## Completed Local Phases

| Phase | Local implementation |
| --- | --- |
| 0 | Product schema, role categories, safety rules, local configuration |
| 1 | Auth, profile, job import, parsing, scoring, eligibility, tracker |
| 2 | Resume and cover-letter drafts, preview, approval, screening answers |
| 3 | Local discovery run using the real ingestion/scoring pipeline |
| 4 | Assisted form package with field mappings and mandatory stop conditions |
| 5 | Pasted-email status detection and follow-up draft generation |

The local app intentionally does not bypass CAPTCHA, submit applications
automatically, scrape restricted sources, or answer sensitive questions without
human review.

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
