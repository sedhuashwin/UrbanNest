# UrbanNest architecture

![Architecture](architecture.png)

![ER diagram](er-diagram.png)

The API uses SQLAlchemy and PostgreSQL 16 with pgvector, plus LangChain clients targeting host Ollama. JWT HS256 and Argon2 implement demo authentication. Missing 768-dimensional Nomic embeddings are generated lazily under row locks; listing edits clear the embedding. A legacy 1536-dimensional vector column is converted to vector(768) with NULL values, retaining non-vector data. Cosine distance retrieves three listings. RAG adds these listings to a Qwen prompt and returns the answer with sources. The HNSW cosine index is available; planner selection is not measured.

See the root README and report for setup, endpoints, test evidence and limitations.
