# UrbanNest

**AI-powered housing & roommate discovery platform** — a locally runnable full-stack portfolio project using fictional housing data.

[![CI](https://github.com/sedhuashwin/UrbanNest/actions/workflows/ci.yml/badge.svg)](https://github.com/sedhuashwin/UrbanNest/actions) · [Presentation](UrbanNest_Presentation.pptx) · [Project report](UrbanNest_Report.pdf)

![UrbanNest homepage](docs/screenshots/homepage.png)

## Overview
UrbanNest combines structured rental search, personal housing preferences, and natural-language discovery in one interface. It uses local Ollama inference rather than a paid cloud AI API. Listings and users are fictional; the repository is public, but the application runs locally.

## Features
- Account registration and JWT login with Argon2 password hashing.
- Property filtering by city, budget, bedroom count and keyword; favorites and owner-scoped listing CRUD.
- Personalized recommendations using city and budget; opt-in roommate scoring based on budget, sleep and cleanliness.
- Semantic search using Nomic 768-dimensional embeddings, PostgreSQL/pgvector cosine distance and top-three retrieval.
- Retrieval-augmented generation (RAG) with LangChain ChatOllama and Qwen 2.5:3b; source listings returned with answers.
- Review summarization from existing fictional reviews; automated tests and continuous integration.

## Architecture
![System architecture](docs/architecture.png)

React/Vite is served by Nginx, which proxies API requests to FastAPI. SQLAlchemy manages PostgreSQL data. LangChain connects the backend to the Ollama service on the Windows host. Compose runs the web, API and database containers. Ollama runs separately.

| Layer | Technology |
|---|---|
| UI | React 19, Vite, Nginx |
| API | Python 3.12, FastAPI, Pydantic, SQLAlchemy |
| Data | PostgreSQL 16, pgvector, JSON fields |
| AI | LangChain Ollama, Qwen 2.5:3b, Nomic Embed Text |
| Security | OAuth2 password form, HS256 JWT, Argon2 |
| Quality | Pytest, Postman, GitHub Actions, Docker Compose |

## Database design
![Entity relationships](docs/er-diagram.png)

Users own zero or more properties; seed properties can have no owner. Favorites use a composite key of user and property IDs. Profiles and reviews are JSON fields. Embeddings are nullable until generated and are invalidated on listing edit.

## How the AI works
1. Populate missing listing embeddings from title, city, rent, bedroom count and description, using `search_document:` inputs.
2. Embed the query with `search_query:`. Validate each vector is 768 dimensions.
3. Rank listings by cosine distance in pgvector and return up to three records. The database has an HNSW cosine index; the query planner chooses the access path.
4. For the assistant, pass those records and the question to Qwen through LangChain. Ask for grounded answers and property IDs. Return the response and source records.
5. For summaries, send the chosen property's reviews to the local model and request a concise pros/cons paragraph.

Roommate matching requires both users to opt in and be in the same city. Budget contributes up to 40 points; sleep and cleanliness contribute 30 points each, including flexible preferences. The result is a heuristic, not a prediction of real-world compatibility.

## Screenshots
| Property search | Roommate matching |
|---|---|
| ![Search](docs/screenshots/search.png) | ![Roommates](docs/screenshots/roommates.png) |
| **Semantic search** (earlier branding) | **RAG assistant** |
| ![Semantic search](docs/screenshots/semantic.png) | ![RAG assistant](docs/screenshots/rag.png) |
| **Review summarization** | **CI** |
| ![Summary](docs/screenshots/summary.png) | ![CI](docs/screenshots/ci.png) |

## Run locally (Windows)
Prerequisites: Docker Desktop with WSL2, Git, Ollama, and sufficient RAM/disk for local models. Clone the repository and open PowerShell in its root:

```powershell
git clone https://github.com/sedhuashwin/UrbanNest.git
cd UrbanNest
Copy-Item .env.example .env
```
Open `.env` and set a fresh random JWT_SECRET (at least 32 characters). Do not commit it. Start Ollama and run:

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
docker compose up --build -d --wait
```
- Website: http://localhost:5173
- Swagger: http://localhost:8001/docs
- Health: http://localhost:8001/health

The backend reaches Ollama at `http://host.docker.internal:11434`. If needed, inspect `docker compose logs api db web`. Sign up using fictional details. For roommate matching, create two opted-in profiles with compatible preferences. Stop with `docker compose down`; **do not use `down -v` unless intentionally deleting the database**. Keep the host ports loopback-only. No API key or paid API credit is required.

## API overview
| Method | Route | Purpose |
|---|---|---|
| GET | `/health`, `/properties`, `/properties/{id}` | Health, search and detail |
| POST | `/signup`, `/login` | Create account and get bearer token |
| GET / PUT | `/profile` | Read and update preferences |
| GET | `/favorites`, `/roommates`, `/recommendations`, `/my-listings` | User-specific features |
| PUT / DELETE | `/favorites/{id}` | Save or remove favorite |
| POST | `/properties` | Create listing |
| PUT / DELETE | `/properties/{id}` | Owner-only edit/delete |
| POST | `/semantic`, `/assistant` | Local AI retrieval and RAG |
| GET | `/reviews/{id}/summary` | Local review summary |

Login accepts `application/x-www-form-urlencoded` with `username` (email) and `password`. Protected routes use `Authorization: Bearer <token>`. Swagger is the complete API reference. The supplied Postman v2 JSON is at `docs/AI-Habitat.postman_collection.json`; newer local-mode Postman clients may require conversion or direct requests. Do not save real tokens in exported collections.

## Testing and evaluation
```powershell
docker compose exec -T api python -m pytest -q
```
Observed local final run: **9 passed, 1 deprecation warning, 9.19 seconds**. Local tests use isolated SQLite and mocked AI; CI provisions a PostgreSQL/pgvector test database and builds the frontend. Observed CI run #4 passed in **45 seconds** (commit `2b91d99`). Manual API tests were reported successful by the operator; no automated Postman collection-run result is claimed.

![Pytest result](docs/screenshots/pytest.png)

| Query | Expected listing | Rank |
|---|---|---:|
| Furnished quiet home close to metro in Chennai | Metro Nest | 1 |
| Pet friendly garden balcony | Green Courtyard | 1 |
| Tech park high speed internet | Tech Park Studio | 1 |

**Hit@1 = 3/3; Hit@3 = 3/3** on the three-query sample. Hit@1 is derived from returned source order. These are retrieval metrics, not overall LLM accuracy. The original evaluation marks grounding review pending. A separate live demonstration correctly returned Metro Nest's rent of 16,000 INR. See [evaluation evidence](docs/evaluation-evidence.json) (reconstructed from the supplied terminal output).

To rerun evaluation, obtain a fresh token from `/login`, place it in the process environment `HABITAT_TOKEN` without publishing it, then execute:

```powershell
docker compose exec -T -e HABITAT_TOKEN=$env:HABITAT_TOKEN -e HABITAT_URL=http://localhost:8000 api python -u evaluate.py
Remove-Item Env:HABITAT_TOKEN -ErrorAction SilentlyContinue
```

## Limitations and future work
- Fictional dataset, only three evaluated retrieval queries; expand relevance and groundedness testing.
- Local CPU/GPU performance varies; no public cloud deployment or load benchmark is claimed.
- Rule-based roommate scores are not validated against real outcomes. LLM responses can be incorrect or extrapolate beyond reviews.
- Demo credentials/configuration must be hardened before any public deployment: HTTPS, rate limits, stronger database secrets, migrations and monitoring.
- Keep `.env`, database backups, tokens and local Postman session files out of Git.

## Repository map
`app.py` — backend models/routes/AI; `frontend/` — UI; `compose.yaml` — service orchestration; `tests/` — automated tests; `evaluate.py` — retrieval evaluation; `docs/` — diagrams and evidence; `.github/workflows/ci.yml` — CI.
