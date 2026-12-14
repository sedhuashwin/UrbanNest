# UrbanNest interview notes

- Problem: combine structured filters, semantic discovery and roommate preferences in a single fictional housing demo.
- Architecture: React/Vite/Nginx -> FastAPI -> SQLAlchemy/PostgreSQL + pgvector; LangChain calls host Ollama.
- Auth: Argon2 password hashing, signed HS256 JWT with one-hour expiry. Protected routes resolve user ID from token. Owner-only mutations return 403 for other users.
- Semantic search: Nomic creates 768D document/query vectors; pgvector ranks by cosine distance; top three results. Listing edits invalidate vectors.
- RAG: retrieve records, include records and question in Qwen prompt, return sources. It is not guaranteed to prevent hallucination.
- Match score: same city and both opted in; 40 budget, 30 sleep, 30 cleanliness. 92% shown in demo is a heuristic score, not accuracy.
- Validation: Pydantic bounds and patterns, database constraints and foreign keys.
- Tests: 9 passed in 9.19s, one dependency warning. CI uses PostgreSQL and frontend build; live three-query retrieval test is separate.
- Limits: fictional data, tiny evaluation, local hosting, no production deployment or scale benchmark.
- Be accurate about AI-assisted implementation and explain what you personally configured, tested and verified.
