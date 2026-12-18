# Tone Neuron 

Tone Neuron is an AI-powered communication coaching platform designed to help users improve their communication skills through interactive experiences and personalized feedback.

## Project Overview

The project is being developed using a modular architecture with a Python backend, PostgreSQL database, Redis caching, and a React-based frontend.

## Technology Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- Redis
- JWT Authentication

### Frontend
- React
- JavaScript
- CSS

### Desktop
- PySide6

### Infrastructure
- Docker
- Git and GitHub

## Implemented Backend Features

- User registration
- Email OTP verification
- Password reset
- JWT access tokens
- Refresh-token rotation
- Refresh-token reuse detection
- Session management
- Logout and logout-all
- IP-based rate limiting
- Redis-backed failed-login protection
- PostgreSQL security event logging

## Project Structure

```text
TONE_NUERON/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── alembic/
│   └── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Local Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd TONE_NUERON
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and replace the placeholder values.

### 5. Start PostgreSQL and Redis

Start the existing Docker services configured for this project.

### 6. Apply database migrations

```powershell
python -m alembic upgrade head
```

### 7. Start FastAPI

```powershell
python -m uvicorn backend.app.main:app --reload --port 8000
```

## API Documentation

Once the backend is running, open the FastAPI Swagger UI at:

`http://127.0.0.1:8000/docs`

## Development Status

Tone Neuron is under active development.

The backend includes authentication, communication analysis and personalized coaching.

## Personalized Coach

Run these commands from the repository root with the backend environment configured.

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests/coach tests/intelligence
.\.venv\Scripts\python.exe -m backend.scripts.demo_coach
```

The demo uses in-memory SQLite, synthetic users, a stub toxicity score and the real Protect policy.
It disables external generation and exercises onboarding, a flagged email, the quiz and weekly progress.
The [seed file](backend/app/coach/seed.yaml) contains three profiles and twenty examples.
Each example gives the zero-based profile index, pattern and synthetic draft.

For deployment, run `python -m alembic upgrade head` against the intended PostgreSQL database.
Revision `b3f8d2c079ea` adds six private tables that cascade from the account. Run
`python -m backend.scripts.cleanup` regularly to erase expired examples even for inactive users.
For local ML inference, first run `.\.venv-ml\Scripts\python.exe -m ml_service.tools.prepare_models --download`.
Compose mounts the prepared `.hf_cache` read-only. Update `ml_service/config/models.json` to change
enabled models or pinned revisions, run preparation again and rebuild the ML service.

### Coach API

Use the existing verified user's bearer token. The Coach operates on the signed-in account only.

1. Send `POST /coach/onboarding` with a body like the following.

   ```json
   {"role":"Coordinator","goal":"Ask for timely updates","languages":["English","Kannada"],"recipients":["clients"],"preferred_lesson_length":"short","retention_days":3}
   ```

2. Send a consented draft to `POST /api/v1/communication/analyze`. A flagged response includes an
   `X-Coach-Receipt` header bound to the account, event and original draft. No coaching record is created yet.
   After the user confirms the flag, send `POST /coach/feedback` with `receipt`, the original `text`,
   `action` (`accept`, `edit` or `override`) and `confirmed: true`. Only send an override when the user
   still wants to practice the pattern. Receipts expire after 30 minutes by default.
   Each event counts once per pattern and returns its immediate fix-it lessons.
3. Send `POST /coach/situations` with `type`, ISO `date`, `recipient` and optional `notes`,
   `pattern` and user-confirmed `recipient_culture`. Only enter preferences the recipient has confirmed.
   Use `PUT` or `DELETE /coach/situations/{id}` to replace or remove the situation.
4. Read `GET /coach/next-lesson` for the highest-ranked pending lesson, its reason and score breakdown,
   or JSON null if none is available. Weekly reviews and preparation are generated on demand.
   Send `POST /coach/lessons/{id}/complete` with zero-based choices such as `{"answers":[0,1]}`
   or `{"skip":true}`. A failed attempt returns a retry. Each passed lesson earns XP once.
5. Read `GET /coach/summary/weekly` for the current and previous Monday-based UTC weeks, XP and streak.

### Privacy controls

Use `GET /coach/profile` to inspect the stored profile, situations, lessons, patterns, attempts and progress.
The same data is in `GET /api/v1/privacy/export`. Use `PATCH /coach/profile` to change preferences,
set `recipient_culture` to null to clear it, or set `retention_days` to 0 to clear retained excerpts
and keep future examples transient. The default retains up to 180 masked characters for three days.
Copied examples inherit the original expiry. Practice examples replace expired text.
Use `PATCH /coach/lessons/{id}/example` with `{"text":"corrected excerpt"}` or `{"text":null}`
to edit or erase an example. Use `DELETE /coach/patterns/{id}` to forget a pattern and its exercises.
Use `DELETE /coach/profile/data` to erase all coaching data while keeping the account.

Templates work offline. For optional rewrites set backend process variables `COACH_LLM_URL`
(the full OpenAI-compatible chat completions URL), `COACH_LLM_MODEL` and optionally `COACH_LLM_KEY`.
When enabled, the provider receives a masked excerpt and declared coaching context.
The existing filter masks email, phone, card, IP and common secret formats. It can miss names
and other personal details. Keep external generation disabled for sensitive material.
Invalid responses or connection failures fall back to local templates.

### Tune coaching without changing Python

Edit [rules.yaml](backend/app/coach/rules.yaml) and restart the API or rebuild its container.
The score adds weighted weekly frequency, recency and upcoming match, then subtracts the mastery penalty.
Recency falls from one to zero over `recency_days`. Raising `weights.upcoming_match` from 5 to 8
adds three points for a matching scheduled situation. Change `xp`, `mastery_passes`, `pass_score`,
`weekly_minimum`, `prep_days` and `difficulty` in the same file. Keep one or two quiz questions
per length and one challenge per difficulty level.

Edit [templates.yaml](backend/app/coach/templates.yaml) to change the six templates per lesson type.
Each pattern has `fix_it`, `pattern` and `prep` explanations, practice and retry examples, quiz prompts,
three useful phrases and three things to avoid. The first useful phrase answers the follow-up.
Map Protect indicators in `flags` and situation types in `situations` to these pattern keys.
Restart after edits and run the demo and tests above. Existing lessons retain their stored quiz.

## Security

Sensitive credentials are stored in environment variables and excluded from version control.

The backend includes session revocation, refresh-token rotation, rate limiting, and security event logging.

## License

No license has been selected yet.


### Phase validation (Windows 11)

Start Docker Desktop with Linux containers enabled. From the repo root in PowerShell, use the backend environment with dependencies installed.

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe e2e/docker_check.py
```

The runner uses `compose.test.yaml` to start a fresh PostgreSQL 17 and Redis 7 pair with temporary storage, generated test credentials and random loopback ports. It checks PostgreSQL with a query and Redis with PING, then runs pytest and the E2E journey. Either failure makes the command fail. Cleanup removes the test project and its volumes. The development stack can stay running. The CI workflow uses the same runner.

To run the individual commands against the development services instead, ensure the dedicated test database exists first. Only use this option with local, disposable test data.

```powershell
.\.venv\Scripts\Activate.ps1
docker compose up -d postgres redis
$exists = docker compose exec -T postgres psql -U tone_neuron -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = 'tone_neuron_test'"
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL is unavailable" }
if ("$exists".Trim() -ne '1') { docker compose exec -T postgres createdb -U tone_neuron tone_neuron_test }
python -m pytest
python e2e/real_user_e2e.py
```

The host backend uses Redis port 6380; the Compose backend connects to Redis on port 6379 inside the network. The test suite resets only the dedicated `tone_neuron_test` database. The phase-0 user journey uses that database inside a rolled-back transaction with real Redis and the real backend routes, while replacing Brevo email delivery and model inference with deterministic test providers. It must exit successfully before moving to the next phase. It is not a live Gmail, microphone or model-quality test. Real local model-weight tests are optional (`TONE_TEST_LOCAL_MODELS=1` after preparing models); fake-model tests run without installing or downloading model weights. Later phase coverage must be added before claiming the product is complete.
