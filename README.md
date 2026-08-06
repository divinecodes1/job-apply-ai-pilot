# ApplyPilot AI

**Agentic, human-in-the-loop job application platform for German Working Student, remote part-time, internship, and selected freelance technology roles.**

> An intelligent job-search operating system — not a mass-application bot.

ApplyPilot AI discovers jobs, verifies eligibility, calculates a transparent match score, generates tailored documents, assists with application forms, requests approval before submission, and tracks every application through the full recruitment lifecycle.

The core principle: **apply intelligently, not indiscriminately.** The success metric is relevant interviews from high-quality, truthful, tailored applications — never the raw number of submissions.

---

## Table of Contents

- [Key Principles](#key-principles)
- [Architecture Overview](#architecture-overview)
- [Multi-Agent System](#multi-agent-system)
- [Application Workflow](#application-workflow)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Core Data Model](#core-data-model)
- [Safety, Compliance & Privacy](#safety-compliance--privacy)
- [Default Quality Controls](#default-quality-controls)
- [Development Roadmap](#development-roadmap)
- [MVP Scope](#mvp-scope)
- [Success Metrics](#success-metrics)

---

## Key Principles

1. **Human-in-the-loop by default.** Documents and submissions require explicit user approval. Automated submission is opt-in, portal-limited, and score-gated.
2. **Strict truthfulness.** No agent fabricates skills, experience, certifications, language levels, or results. Everything traces to a *verified fact* or *user-approved claim*.
3. **Deterministic where it matters.** Eligibility and legal constraints use rule-based engines. AI is used for interpretation, writing, ranking, and explanation — never for legal declarations.
4. **Transparent scoring.** A match score is never shown without its explanation (strong matches, transferable experience, missing/uncertain items).
5. **Respect platform rules.** Never bypass CAPTCHA, bot protection, rate limits, access controls, or platform Terms of Service.
6. **Privacy-first.** Restricted personal data (passport, full address, DOB, health, financial, diversity, legal declarations) is never auto-exposed.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Next.js Dashboard (UI)                    │
│   Job Feed · Priority Queue · Review · Approval · Tracker    │
└───────────────────────────┬─────────────────────────────────┘
                            │ REST / SSE
┌───────────────────────────▼─────────────────────────────────┐
│                    FastAPI Backend (API)                     │
│         Auth · RBAC · Orchestration · Doc Service            │
└───────┬──────────────────┬───────────────────┬──────────────┘
        │                  │                   │
┌───────▼──────┐   ┌───────▼───────┐   ┌───────▼──────────────┐
│  Agent Layer │   │  Rule Engines │   │  Background Workers  │
│ (Orchestrator│   │ (Eligibility, │   │ (Discovery, Parsing, │
│  + 15 agents)│   │  Compliance)  │   │  Playwright, Gmail)  │
└───────┬──────┘   └───────────────┘   └──────────┬───────────┘
        │                                         │
┌───────▼─────────────────────────────────────────▼───────────┐
│  PostgreSQL + pgvector  ·  Redis (queues)  ·  Object Storage │
└──────────────────────────────────────────────────────────────┘
```

**Design rule:** Use deterministic rules for eligibility and legal constraints. Use AI for interpretation, writing, ranking, and explanation.

---

## Multi-Agent System

The **Orchestrator Agent** controls the full workflow and decides which agent runs next. All agents operate over the shared candidate knowledge base and emit auditable events.

| Agent | Responsibility |
|-------|----------------|
| **Orchestrator** | Controls the workflow; sequences agents; manages state machine. |
| **Candidate Profile** | Maintains verified facts, preferences, documents, approved answers. |
| **Job Discovery** | Collects opportunities from supported sources and search alerts. |
| **Job Parser** | Extracts title, company, location, employment type, skills, language & student requirements, hours, dates, application URL. |
| **Employment Classification** | Distinguishes Werkstudent, internship, remote, full-time, freelance. |
| **Eligibility** | Rejects roles violating hard requirements; routes ambiguous ones to review. |
| **Match Scoring** | Computes a transparent compatibility score with explanation. |
| **Duplicate Detection** | Detects the same role across portals (company, title, location, description similarity, URL, external ID). |
| **Resume** | Selects and tailors the best master resume variant. |
| **Cover Letter** | Generates company- and role-specific letters. |
| **Screening Answer** | Produces truthful answers from approved candidate data only. |
| **Form Completion** | Maps candidate data to application fields. |
| **Compliance** | Halts the workflow on uncertain, sensitive, unsupported, or legally significant items. |
| **Submission** | Submits only when the portal permits automation and approval requirements are satisfied. |
| **Follow-Up** | Prepares recruiter follow-ups, interview confirmations, thank-you messages. |

---

## Application Workflow

```
Job sources
  → Discovery & ingestion
    → Original vacancy verification
      → Job-description parsing
        → Employment-type classification
          → Eligibility filtering
            → Duplicate & quality checks
              → AI match scoring
                → Resume strategy selection
                  → Resume & cover-letter generation
                    → Application-question preparation
                      → HUMAN REVIEW & APPROVAL   ◄── gate
                        → Permitted form completion
                          → FINAL SUBMISSION APPROVAL  ◄── gate
                            → Application tracking
                              → Email & status monitoring
                                → Follow-up & interview support
```

### Opportunity classification (required before scoring)

`Werkstudent Employment` · `Remote Part-Time` · `Internship` · `Freelance Contract` · `Temporary Project` · `Full-Time` · `Shift-Based Student Work`

### Browser automation levels

- **Level 1 — Assisted (MVP):** Agent generates docs & answers; user completes and submits manually.
- **Level 2 — Automated form completion:** Playwright fills standard fields, uploads docs, captures screenshots, and **stops before final submission**.
- **Level 3 — Approved submission:** Only for tested adapters, stable forms, roles above minimum score, applications without sensitive questions, and portals whose rules permit automation.

**Mandatory stop conditions (all levels):** CAPTCHA, e-signatures, legal declarations, diversity questions, background-check consent, security-clearance questions, unknown salary requirements, unclear relocation commitments, unsupported claims.

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js, TypeScript, server-side auth, responsive dashboard |
| **Backend** | Python, FastAPI, REST APIs, background workers, RBAC |
| **Database** | PostgreSQL, pgvector (semantic search), Redis (queues/state) |
| **Storage** | Object storage for documents & screenshots |
| **AI / Orchestration** | Structured LLM outputs, RAG, skills taxonomy, embedding-based matching, rule-based eligibility, agent state machine, prompt/response versioning |
| **Browser Automation** | Playwright, portal adapters, manual takeover, screenshot logging, rate limiting |
| **Cloud / DevOps** | Docker, CI/CD, Terraform, managed Postgres & object storage, secret manager, Prometheus, Grafana, error tracking |

> Kubernetes should be added only when the workload justifies the operational complexity.

---

## Repository Structure

Proposed monorepo layout for implementation:

```
apply-pilot-ai/
├── README.md
├── docker-compose.yml
├── .env.example
├── frontend/                # Next.js + TypeScript dashboard
│   ├── app/                 # Job Feed, Priority Queue, Review, Approval, Tracker, Analytics
│   ├── components/
│   └── lib/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── main.py
│   │   ├── api/             # REST routes
│   │   ├── agents/          # Orchestrator + specialized agents
│   │   ├── engines/         # Deterministic eligibility & compliance rules
│   │   ├── scoring/         # Match-scoring weights & explanation
│   │   ├── documents/       # Resume/cover-letter/ATS generation
│   │   ├── discovery/       # Source adapters & duplicate detection
│   │   ├── automation/      # Playwright service & portal adapters
│   │   ├── integrations/    # Gmail / communication layer
│   │   ├── models/          # SQLAlchemy models (data model below)
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── workers/         # Background jobs (Redis queues)
│   │   └── core/            # Config, auth, RBAC, audit logging
│   ├── alembic/             # DB migrations
│   └── tests/
├── infra/                   # Terraform, Dockerfiles, CI/CD
└── docs/                    # Product plan, schemas, portal notes
```

---

## Getting Started

The local MVP is scaffolded and runnable. It includes FastAPI auth/profile/job
tracking APIs, deterministic parsing and scoring, local document draft
generation, audit events, and a Next.js dashboard.

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ and pnpm/npm (frontend)
- Python 3.11+ and `uv`/`pip` (backend)
- PostgreSQL 16+ with the `pgvector` extension
- Redis 7+

### Quick start (local)

```bash
# 1. Clone and configure
cp .env.example .env          # fill in secrets (see Configuration)

# 2. Optional infrastructure
docker-compose up -d postgres redis

# 3. Backend (SQLite default)
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --host 127.0.0.1 --port 8000

# 4. Frontend
cd ../frontend
npm install
npm run dev
```

Dashboard: `http://localhost:3000` · API: `http://localhost:8000/docs`

### Windows backend helper

On this Windows machine, the existing Python 3.14 install is split between
`C:\Python314` and `%LOCALAPPDATA%\Programs\Python\Python314`. Use the helper
script when starting the backend locally:

```powershell
cd backend
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run-dev.ps1
```

Then start the frontend in another terminal:

```powershell
cd frontend
npm run dev
```

### Implemented MVP

- Authentication and candidate profile creation.
- Manual job import with deterministic parsing.
- Eligibility checks, duplicate detection, and transparent match scoring.
- Application tracker with stage updates.
- Local resume and cover-letter draft generation.
- Document approval status and audit event log.
- Dockerfile for the backend service used by `docker-compose.yml`.

### Completed Local Phases

- **Phase 0 - Product Definition:** profile schema, role categories, rules, resume variants, and safety boundaries.
- **Phase 1 - Candidate Intelligence & Tracker:** auth, profile, manual job import, parsing, eligibility, scoring, duplicate detection, and tracker.
- **Phase 2 - Document Intelligence:** resume drafts, cover-letter drafts, document preview, approval status, and screening-answer drafts.
- **Phase 3 - Automated Discovery:** local discovery run that creates scored opportunities through the same ingestion pipeline used by external adapters.
- **Phase 4 - Browser Assistance:** assisted form-completion package with field mappings, approved-document uploads, stop conditions, and no final auto-submit.
- **Phase 5 - Gmail & Follow-Up:** pasted-email status detection, application stage updates, and recruiter follow-up draft generation.

External job feeds, Gmail OAuth, browser-controlled portal adapters, PDF/DOCX rendering,
and final approved submission remain integration work, not local core-product work.

---

## Configuration

Store all secrets in the secret manager (never in plain text). `.env.example` should document:

```dotenv
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/applypilot
REDIS_URL=redis://localhost:6379/0

# Object storage
STORAGE_BUCKET=
STORAGE_ACCESS_KEY=
STORAGE_SECRET_KEY=

# LLM provider (structured outputs)
LLM_API_KEY=
LLM_MODEL=

# Gmail integration (OAuth)
GMAIL_CLIENT_ID=
GMAIL_CLIENT_SECRET=

# Auth
JWT_SECRET=
SESSION_TTL_MINUTES=60
```

### Target role categories (search config)

Working Student roles across **AI/ML, Full-Stack, Cloud, DevOps, Platform, MLOps, Data, IoT, Edge AI, Embedded, Automotive Software, Cybersecurity/IAM** — searched in English **and** German (`Werkstudent Künstliche Intelligenz`, `Werkstudent DevOps`, `Werkstudent Machine Learning`, …).

### Job source tiers

| Tier | Sources |
|------|---------|
| **1 — Primary DE tech** | LinkedIn, StepStone, Indeed DE, Workwise, EnglishJobs.de, Arbeitsagentur, company career pages |
| **2 — Student/graduate** | WorkingStudentJobs.de, Stellenwerk, StudentJob DE, Jobmensa, Absolventa, Jobvalley |
| **3 — Research/startup** | XING, Gründerszene, startups, university portals, Fraunhofer, automotive/semiconductor/robotics/automation |
| **4 — Remote boards** | We Work Remotely, Remotive, Remote OK, Remote.co, NoDesk, LinkedIn/Indeed Remote |
| **5 — Freelance** | Upwork, Toptal, Freelancer (never presented as Werkstudent contracts) |
| **Shift-work mode** | Zenjob et al. (optional, isolated from the tech pipeline) |

**Rule:** when a job is found via an aggregator, resolve the original company vacancy and prefer it as the application source.

---

## Core Data Model

| Entity | Key fields |
|--------|-----------|
| **Candidate** | Profile, education, experience, skills, projects, certifications, preferences, work authorization |
| **Job** | Source, original URL, company, role, description, location, employment type, language requirements, skills, deadline, status |
| **Match Report** | Total score, score breakdown, strong matches, transferable skills, missing skills, eligibility decisions |
| **Application** | Job, submitted documents, screening answers, submission date, current stage, recruiter, follow-up date, notes, outcome |
| **Document Version** | Master profile, generated resume, cover letter, job ID, generation timestamp, user approval status |
| **Audit Event** | Agent action, input source, decision, user approval, browser screenshot, submission result, timestamp |

### Match-scoring weights

**German Werkstudent:** Required skills 30% · Experience 20% · Projects/domain 15% · Education 10% · Cloud/DevOps 10% · AI/Full-stack 10% · Location/availability 5%

**Remote:** Tech match 30% · Part-time/student compatibility 25% · Germany employment compatibility 15% · English suitability 10% · Remote-work compatibility 10% · Experience-level 10%

**Thresholds:** `90–100` priority · `80–89` prepare full application · `75–79` prepare after checking gaps · `65–74` manual review · `<65` do not auto-proceed.

### Application tracker stages

`Discovered → Verified → Analysed → Documents ready → Approval required → Form prepared → Submitted → Assessment → Interview → Rejected → Offer → Withdrawn`

### Master resume variants

Full-Stack AI · Cloud & DevOps · MLOps & AI Infrastructure · Data Engineering · IoT & Edge AI · Automotive Software.

---

## Safety, Compliance & Privacy

- **Strict truthfulness:** agents never fabricate skills, employment history, certifications, project results, language/German proficiency, production or hardware experience.
- **Compliance Agent halts** on uncertain, sensitive, unsupported, or legally important items.
- **Restricted data never auto-exposed:** passport, full address, DOB (unless genuinely required), health, financial, ID documents, diversity, legal declarations.
- **Security:** encrypted secrets & stored documents, least-privilege access, secure auth, session expiration, audit logs, portal credential isolation, no plain-text passwords, no sensitive data sent to unnecessary AI services.
- **User data control:** delete individual jobs, generated documents, browser-session data, stored credentials, or the entire account & history. Data export supported.
- **Platform respect:** never bypass CAPTCHA, bot protection, rate limits, access controls, or platform restrictions.

---

## Default Quality Controls

| Setting | Default |
|---------|---------|
| Minimum match score | 75% |
| Max prepared applications / day | 8 |
| Max submitted applications / day | 5 |
| Tailored resume | Always |
| Cover letter | When useful or required |
| Duplicate applications | Blocked |
| Sensitive answers | Manual approval |
| Final submission | Manual approval |
| CAPTCHA handling | Manual takeover |
| Unsupported portals | Assisted workflow |
| Application audit log | Enabled |

> Focus: **3–8 relevant, tailored applications per day**, not hundreds of generic submissions.

---

## Development Roadmap

| Phase | Duration | Focus |
|-------|----------|-------|
| **0 — Product Definition** | 3–5 days | Profile schema, role categories, portal priority, filters, rules, resume variants, answer library |
| **1 — Candidate Intelligence & Tracker** | 2 weeks | Auth, profile, resume ingestion, skills taxonomy, manual import, JD parser, eligibility engine, scoring, tracker |
| **2 — Document Intelligence** | 2–3 weeks | Resume tailoring, cover letters, screening answers, PDF gen, ATS validation, comparison, approval workflow |
| **3 — Automated Discovery** | 2–3 weeks | Search feeds, APIs, email alerts, permitted adapters, duplicate detection, vacancy lookup, scheduling |
| **4 — Browser Assistance** | 3–4 weeks | Playwright service, field mapping, uploads, answer insertion, screenshots, manual takeover, approval screen |
| **5 — Gmail & Follow-Up** | 1–2 weeks | Email detection, status updates, deadline extraction, interview detection, follow-up drafts, weekly summary |
| **6 — Advanced Automation** | later | Trusted adapters, limited approved submission, interview prep, skill-gap advice, analytics, multi-user |

Start Phase 4 with **one or two stable application systems** rather than every portal at once.

---

## MVP Scope

**Included:** candidate profile · resume & skills parser · manual job URL/description input · classification · eligibility filtering · transparent match scoring · duplicate detection · tailored resume generation · cover letters · screening answers · approval workflow · job tracker · document history · assisted application mode.

**Explicitly excluded from MVP:** universal portal automation · CAPTCHA solving · unrestricted auto-submission · mass applications · automatic answers to sensitive questions · unsupported scraping · automatic legal declarations.

---

## Success Metrics

**Product quality:** JD parsing accuracy · duplicate-detection accuracy · eligibility accuracy · unsupported-claim rate · document-generation failure rate · form-completion accuracy.

**Job search:** eligible jobs/week · applications prepared/approved/submitted · recruiter response rate · assessment rate · interview rate · offer rate · avg time per application · best-performing portal & resume variant.

> **The main success metric is not the number of applications — it is the number of relevant interviews generated from high-quality, truthful, tailored applications.**

---

*ApplyPilot AI helps candidates apply intelligently — not indiscriminately. It combines AI reasoning, full-stack engineering, browser automation, cloud infrastructure, security, and human approval into one practical job-search platform.*
