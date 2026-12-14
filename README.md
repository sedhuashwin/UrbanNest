# AI Habitat
A full-stack portfolio application using fictional housing data. React, FastAPI, PostgreSQL + pgvector, LangChain Ollama, JWT/Argon2, Pytest, Docker and GitHub Actions. No Locust, Java or other excluded technologies.

## Start on Windows (fresh installation)
1. Install and open Docker Desktop with WSL2. Extract the archive and open PowerShell in the AI-Habitat folder.
2. Run `Copy-Item .env.example .env` then `notepad .env`. Set a random JWT_SECRET (at least 32 characters); Never commit .env. No API key is needed. Install Ollama on Windows and run `ollama pull qwen2.5:3b` and `ollama pull nomic-embed-text`. Docker reaches Ollama through host.docker.internal:11434.
3. Run `docker compose up --build -d --wait`. Open http://localhost:5173 and http://localhost:8001/docs. If startup fails run `docker compose logs api db web`.
4. Sign up and log in. Search by city, rent, bedrooms and keywords. Save a favorite and open Favorites. Create/edit/delete a fictional property via My listings. Save your preferences and opt in to roommate matching. Register a second demo account and save compatible preferences to see a match. Use fictional personal details only.
5. With Ollama running, ask `quiet furnished home near metro` in AI assistant. Try semantic search, ask a question and check source cards; try summarizing reviews on a seed listing.
6. Run `docker compose exec api python -m pytest -q` (isolated SQLite tests, mocked AI). For PostgreSQL tests use GitHub Actions, which provisions a separate pgvector test database. Never point TEST_DATABASE_URL at production.
7. Live evaluation: use Swagger /login to get an access token. In PowerShell set `$env:HABITAT_TOKEN='paste-token'`, then `docker compose exec -e HABITAT_TOKEN=$env:HABITAT_TOKEN -e HABITAT_URL=http://localhost:8000 api python evaluate.py | Tee-Object docs/live-evaluation.json`. Inspect source listings and mark each answer grounded or not; the script measures retrieval hit@3, not factual accuracy. Keep token private.
8. Stop using `docker compose down`. `docker compose down -v` erases all data; only use for deliberate reset. The Ollama upgrade automatically replaces old 1536-dimensional embeddings with NULL and regenerates them on first search. Other tables and listing fields are preserved. Back up before upgrading.

## Publish and deploy
Create an empty GitHub repo, initialize Git inside this folder, commit and push. Check Actions for backend PostgreSQL tests and frontend build. For a cloud demo, a separate Ollama installation and reachable private endpoint are required. Local demonstration is free of API charges; cloud hosting is not included. Keep ports loopback-only and use SSH tunneling (`ssh -L 5173:127.0.0.1:5173 -L 8001:127.0.0.1:8001 user@server`) to demo privately. Public deployment additionally needs HTTPS, secure secrets, restricted firewall, abuse controls, backups and migrations. No cloud resource has been provisioned.

## Implementation notes
`app.py` contains SQLAlchemy models, routes, authentication and AI services. `frontend/src.jsx` implements six views with a same-origin Nginx proxy in Docker. `evaluate.py` calls real AI endpoints and records actual results. `docs/` contains architecture, checklist, Postman collection and observed test evidence. The RAG assistant uses top-three cosine retrieval and prompts, not a guarantee of factual grounding. Roommate score: same-city gate; budget 40, sleep 30, cleanliness 30; both users must opt in. New listing edits invalidate embeddings. Demo-only; schema creation is not a migration system. No live property feed, booking or payments. No production security claims.

## Local AI upgrade
The provider is ChatOllama with Qwen 2.5:3b and OllamaEmbeddings with Nomic Embed Text (768 dimensions). The previous PPT and PDF describe the original OpenAI design and need updating after live evaluation. Do not report OpenAI as the provider for this version.
