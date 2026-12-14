# Architecture
```mermaid
flowchart TD
  A[React UI] --> B[Nginx /api proxy]
  B --> C[FastAPI + JWT]
  C --> D[SQLAlchemy]
  D --> E[PostgreSQL + pgvector]
  C --> F[LangChain OpenAI]
  F --> G[OpenAI API]
```
```mermaid
erDiagram
 USER ||--o{ PROPERTY : owns
 USER ||--o{ FAVORITE : saves
 PROPERTY ||--o{ FAVORITE : referenced_by
 USER { int id PK string email string password json profile }
 PROPERTY { int id PK int owner_id FK string title string city int rent int bedrooms string description json reviews vector embedding }
 FAVORITE { int user_id PK,FK int property_id PK,FK }
```
Seed listings have null owner IDs and cannot be edited by ordinary users. AI requests embed missing listings and the query, rank by cosine distance, and provide three retrieved sources to the chat model. Profile recommendations are deterministic city/budget filters.
