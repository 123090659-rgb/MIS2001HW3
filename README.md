# MIS2001 Individual Assignment 3 — Task Tracker

A simple task-tracker application demonstrating **logical separation of components**, **containerization with Docker**, and **CI/CD automation with GitHub Actions**.

## Application Architecture

The application is logically separated into three independent components:

| Component | Technology | Role |
|-----------|------------|------|
| **Frontend** | HTML/CSS/JS served by nginx | Static UI; reverse-proxies `/api/*` to the backend |
| **Backend** | Python Flask (REST API) | Business logic; task CRUD endpoints |
| **Database** | PostgreSQL (SQLite when running locally without Docker) | Persistence (`tasks` table) |

```
Browser ──> frontend (nginx :8080) ──> backend (Flask :5000) ──> db (PostgreSQL :5432)
```

### REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/tasks` | List all tasks |
| POST | `/api/tasks` | Create a task (`{"title": "..."}`) |
| PUT | `/api/tasks/<id>` | Update title / done state |
| DELETE | `/api/tasks/<id>` | Delete a task |

## Containerization (Docker)

- `backend/Dockerfile` — Python 3.11-slim image running the API with gunicorn
- `frontend/Dockerfile` — nginx serving the static UI and proxying API calls
- `docker-compose.yml` — orchestrates `db`, `backend`, `frontend` with healthcheck ordering and a persistent volume (`db-data`)
- `database/init.sql` — schema initialization for the PostgreSQL container

### Deploy with Docker (recommended)

Requires **Docker Desktop** (or Docker Engine + Compose v2). No other special settings needed:

```bash
docker compose up -d --build
```

Then open **http://localhost:8080** in your browser.

To stop and clean up:

```bash
docker compose down        # keep data
docker compose down -v     # remove database volume
```

### Deploy without Docker (plain local run)

Requires Python 3.11+. Without any environment variables the backend falls back to a local **SQLite** file, so no database server is needed:

```bash
pip install -r backend/requirements.txt
python backend/app.py
```

- API available at **http://localhost:5000/api/**
- Frontend: open `frontend/index.html` directly in a browser (CORS is enabled), or serve it with any static file server.

## CI/CD Automation (GitHub Actions)

| Workflow | Trigger | Actions |
|----------|---------|---------|
| **CI** (`.github/workflows/ci.yml`) | push / pull request to `main` | Runs backend pytest on Python 3.11 & 3.12; validates `docker compose config` and builds both Docker images |
| **CD** (`.github/workflows/cd.yml`) | push to `main` | Builds all component images, boots the full stack with `docker compose up --wait`, runs end-to-end smoke tests (health check → create task → verify persistence), then publishes the backend & frontend images to **GHCR** |

## Repository History

- **Step 1** — Initial application (frontend + backend + database), deployable locally (root commit).
- **Step 3** — Pull request **#1** (`feature/containerization` → `main`) added all Docker files, showing the separation of components.
- **Step 4** — GitHub Actions workflows `ci.yml` and `cd.yml` with successful runs.
