# auth_system

Lightweight authentication service (FastAPI-style) with JWT and Google OAuth support. Includes async PostgreSQL integration and Alembic migrations.

## Features
- Username/password auth with hashed passwords
- JWT access tokens (configurable expiration & algorithm)
- Google OAuth sign-in flow
- Async PostgreSQL (asyncpg + SQLAlchemy async)
- Alembic migrations

## Requirements
- Windows 10/11
- Python 3.8+ (project uses 3.8 in the venv)
- PostgreSQL
- Recommended: use the project's virtual environment

## Environment
Create a `.env` at the repository root or set these variables in the environment:

- DATABASE_URL (example): `postgresql+asyncpg://username:password@localhost/dbname`
- SECRET_KEY: strong secret for signing JWTs
- ALGORITHM: e.g. `HS256`
- ACCESS_TOKEN_EXPIRE_MINUTES: integer
- GOOGLE_CLIENT_ID
- GOOGLE_CLIENT_SECRET
- FRONTEND_URL: frontend callback/redirect origin

(An example .env is included at `d:\o_auth_template\.env`.)

## Setup (Windows PowerShell)
1. From project root:
   - Create and activate venv (if not already):
       python -m venv venv
       .\venv\Scripts\Activate.ps1
2. Upgrade packaging tools (helps avoid wheel resolution issues):
       python -m pip install --upgrade pip setuptools wheel
3. Install dependencies:
       python -m pip install -r .\auth_system\requirements.txt
   - If using the uv tool and the active venv is preferred:
       uv add --active -r .\auth_system\requirements.txt
   - If cryptography fails to resolve: upgrade pip/setuptools/wheel or relax the cryptography pin in requirements.txt.

## Database & Migrations
- Set `DATABASE_URL` in `.env`.
- Create the DB user/database as required.
- Run Alembic migrations from project root:
       cd .\auth_system
       alembic upgrade head
  (Alembic is configured under `alembic/`.)

## Run (development)
From `.\auth_system` folder:
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Notes:
- The main FastAPI app is `app.main:app`.
- Adjust host/port as needed.
- FRONTEND_URL should match the OAuth redirect/origin used by the frontend.

## Google OAuth
- Create OAuth credentials in Google Cloud Console.
- Set authorized redirect URI to match the route used by `routers/google_auth.py` (e.g. `{BACKEND_URL}/auth/google/callback`) and set `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` in `.env`.
- Ensure FRONTEND_URL is set so frontend receives tokens/callback.

## Project layout
- requirements.txt
- alembic/ — migration config & versions
- app/
  - main.py — application entry
  - config/ — database & config helpers
  - dependencies/ — dependency injectors (auth, db)
  - models/ — SQLAlchemy models (user)
  - routers/ — auth & google_auth endpoints
  - schemas/ — pydantic request/response models
  - utils/ — google_oauth, security helpers

## Troubleshooting
- "cryptography==41.0.8 not found" — run:
       python -m pip install --upgrade pip setuptools wheel
  then retry install. If needed, change requirements to a compatible cryptography version.
- Permission errors when upgrading pip inside a venv:
       python -m pip install --upgrade pip
  Avoid replacing a running `pip.exe`; use `python -m pip`.
- `uv` tool created `.venv` while an active `venv` exists — use `uv add --active` to target the activated virtual environment or remove the unused `.venv`.

## Security notes
- Replace `SECRET_KEY` before production.
- Use HTTPS in production for OAuth and token transport.
- Rotate Google client secrets and other credentials as needed.

## Maintenance
- Update pinned dependencies carefully.
- Run Alembic migrations after model changes.

License: repository-specific (add license file as required).