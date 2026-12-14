# Interview preparation
- Why PostgreSQL and pgvector? Relational data and embeddings can coexist; cosine distance ranks similar vectors.
- How is authentication implemented? Argon2 hashes passwords; JWT contains a user ID and expiration; protected routes verify the signature.
- How do favorites prevent duplication? Composite primary key on user and property; idempotent PUT.
- Who can edit properties? Only the authenticated owner; seed records cannot be edited by ordinary users.
- What is RAG? Retrieve relevant listing records and pass them as context to the LLM; return sources for verification.
- How does matching work? Same-city and mutual opt-in; score uses budget similarity, sleep and cleanliness preferences.
- How is evaluation measured? Hit@3 on three labeled queries; manually inspect answer grounding and incorrect claims. No live results yet.
- What did tests verify? Local API tests use SQLite; mocked provider tests exercise response wiring, not model accuracy. CI is configured for PostgreSQL but has not run.
