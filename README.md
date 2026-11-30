# Career AI

Full-stack career toolkit: upload a resume + job description once, then optimize, analyze, coach, interview, and generate documents from the same session.

**Live demo:** [https://career-copilot-ai-elir.onrender.com](https://career-copilot-ai-elir.onrender.com)

| | |
|---|---|
| Login | `admin@careerai.local` / `admin123` |
| Repo | [ParidhiGoel26/career-copilot-ai](https://github.com/ParidhiGoel26/career-copilot-ai) |

> Free Render instances sleep when idle — the first request after a while can take ~30–50 seconds.

---

## Features

| Tool | What it does |
|------|----------------|
| **Resume Optimizer** | PDF upload → JD-tailored resume, side-by-side diff, ATS score, PDF download |
| **Analysis** | ATS keywords, skill gaps, AI recruiter review |
| **Learning Roadmap** | JD-based study plan (timeline, hours/week, goals) with persistent checklists |
| **AI Career Coach** | RAG chat grounded in your resume, JD, and optional profiles |
| **Interview Prep** | Mixed question set + voice answers (Web Speech API) + final scored report |
| **Documents** | Cover letters & outreach emails (TXT/PDF) |
| **History** | Saved resumes and past JD searches per account |

Complete **Resume Optimizer** first so other tools can reuse your resume and JD.

---

## Tech stack

- **App:** Python 3 · Flask · Jinja2 · JWT cookie auth
- **AI:** Groq (OpenAI-compatible client), rate-limit retries
- **Storage:** JSON files by default; SQLAlchemy (SQLite/Postgres) via `USE_DATABASE`
- **RAG:** TF-IDF by default; embeddings via `USE_EMBEDDINGS`
- **Jobs:** In-process thread pool or Redis + RQ via `USE_ASYNC_JOBS`
- **Ops:** Docker · docker-compose · `/health` `/ready` `/metrics` · pytest
- **PDF:** pdfplumber (parse) · ReportLab (export)

See [ARCHITECTURE.md](ARCHITECTURE.md) for request flow, data model, and interview talking points.

---

## Project structure

```text
career-copilot-ai/
├── backend/
│   ├── app.py                 # Routes, auth hooks, session/blob wiring
│   ├── requirements.txt
│   ├── tests/                 # pytest suite
│   ├── uploads/               # PDFs + session blobs (gitignored content)
│   └── utils/                 # Optimizer, RAG, jobs, DB, auth, roadmap, …
├── frontend/
│   ├── templates/             # Jinja pages
│   └── static/                # CSS + jobs.js
├── Dockerfile
├── docker-compose.yml
├── render.yaml                # Render blueprint
├── .env.example
└── README.md
```

---

## Quick start (local)

**Prerequisites:** Python 3.10+, [Groq API key](https://console.groq.com/keys)

```bash
git clone https://github.com/ParidhiGoel26/career-copilot-ai.git
cd career-copilot-ai

cp .env.example .env
# Edit .env — set GROQ_API_KEY and GROQ_MODEL (must be a model your Groq account can use)

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r backend/requirements.txt

# Windows (recommended)
.\venv\Scripts\python.exe backend\app.py
# macOS / Linux
python backend/app.py
```

Open **http://127.0.0.1:5000** and sign in with `admin@careerai.local` / `admin123` (created on first run).

### Minimal `.env`

```env
GROQ_API_KEY=gsk_...
GROQ_MODEL=qwen/qwen3.8-27b
FLASK_SECRET_KEY=change-me
JWT_SECRET_KEY=change-me-too
DEMO_MODE=false
```

Demo mode is **permanently disabled** in the app — a Groq key is required.

---

## Typical workflow

1. **Resume Optimizer** — upload PDF + paste JD → review optimized resume  
2. **Analysis** / **Learning Roadmap** — gaps + a checklist study plan  
3. **Career Coach** / **Interview Prep** — practice with session context  
4. **Documents** — cover letter / email export  

---

## Configuration

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Groq API key (`GROQ_KEY` also accepted) |
| `GROQ_MODEL` | Yes* | Model your account can access (e.g. `qwen/qwen3.8-27b`) |
| `FLASK_SECRET_KEY` | Recommended | Session secret |
| `JWT_SECRET_KEY` | Recommended | Auth token secret |
| `DEFAULT_USER_EMAIL` | No | First-run admin email (default `admin@careerai.local`) |
| `DEFAULT_USER_PASSWORD` | No | First-run admin password (default `admin123`) |
| `USE_DATABASE` | No | `true` → SQLAlchemy (`DATABASE_URL`, else SQLite) |
| `USE_EMBEDDINGS` | No | `true` → embedding RAG |
| `USE_ASYNC_JOBS` | No | `true` → `202` + poll `GET /jobs/<id>` |
| `JOB_BACKEND` | No | `memory` (default) or `redis` |
| `REDIS_URL` | No | Required when `JOB_BACKEND=redis` |

\*Defaults in code may not match every Groq account — set `GROQ_MODEL` explicitly.

---

## Docker

```bash
docker compose up --build
```

Web app on port **5000**, with optional Postgres + Redis services in `docker-compose.yml`.

---

## Deploy (Render)

This repo includes `render.yaml`. The live service auto-deploys from `main`.

1. Connect the GitHub repo in [Render](https://dashboard.render.com)  
2. Set `GROQ_API_KEY` (and confirm `GROQ_MODEL`)  
3. Deploy — health check: `/health`  

---

## Tests

```bash
cd backend
# Windows
..\venv\Scripts\python.exe -m pytest tests -q
# macOS / Linux
pytest tests -q
```

---

## Troubleshooting

**`ModuleNotFoundError`** — use the venv Python:

```bash
.\venv\Scripts\python.exe backend\app.py
```

**Stale Flask / wrong routes** — stop old processes, then start one instance:

```powershell
Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
  Where-Object { $_.CommandLine -like '*backend*app.py*' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
.\venv\Scripts\python.exe backend\app.py
```

**Groq rate limit / empty optimize** — wait a minute and retry; the app retries with backoff. Check model access and [Groq limits](https://console.groq.com/settings/limits).

**Invalid login on a fresh deploy** — use `DEFAULT_USER_EMAIL` / `DEFAULT_USER_PASSWORD` from the host env (Render), or register a new account.

---

## License

Private / educational use. Add a license file if you open-source the project.

## Author

**Paridhi Goel**
