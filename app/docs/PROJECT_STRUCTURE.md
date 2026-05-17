# Library API — Project Structure

Detailed reference for the **libraryapi** FastAPI application: folder layout, layers, database, endpoints, and deployment.

---

## Overview

| Item | Value |
|------|--------|
| **Stack** | Python, FastAPI, SQLAlchemy, Pydantic, SQLite |
| **Pattern** | Layered API (routes → services → models) |
| **API prefix** | `/api/v1` |
| **Database file** | `libraryapidb.sqlite` (local) or `/app/data/libraryapidb.sqlite` (Docker) |
| **Default port (local)** | `8000` (uvicorn) |
| **Docker port** | `7002` → container `8000` |

---

## Directory Tree

```
libraryapi/
│
├── app/                          # Application source code
│   ├── main.py                   # FastAPI app entry, lifespan, root route
│   │
│   ├── api/                      # HTTP layer (routers)
│   │   └── v1/
│   │       ├── api.py            # Aggregates all v1 routers
│   │       └── routes/
│   │           ├── authors.py    # Author CRUD endpoints
│   │           ├── books.py      # Book CRUD endpoints
│   │           ├── users.py      # User CRUD endpoints
│   │           ├── posts.py      # Post CRUD endpoints
│   │           └── wall.py       # Social wall feed endpoint
│   │
│   ├── core/                     # App-wide configuration & security
│   │   ├── config.py             # Settings (env, DB URL, secrets)
│   │   └── security.py           # Password hashing (bcrypt)
│   │
│   ├── models/                   # SQLAlchemy ORM entities (DB tables)
│   │   ├── __init__.py           # Exports Author, Book, User, Post
│   │   ├── author.py
│   │   ├── book.py
│   │   ├── user.py
│   │   └── post.py
│   │
│   ├── schemas/                  # Pydantic request/response models
│   │   ├── author.py
│   │   ├── book.py
│   │   ├── user.py
│   │   └── post.py               # Includes WallPostResponse
│   │
│   ├── services/                 # Business logic & DB operations
│   │   ├── author_service.py
│   │   ├── book_service.py
│   │   ├── user_service.py
│   │   └── post_service.py       # Includes get_wall()
│   │
│   ├── db/                       # Database engine & session
│   │   ├── base.py               # SQLAlchemy declarative Base
│   │   └── database.py           # Engine, SessionLocal, get_db()
│   │
│   └── utils/
│       └── helpers.py            # Pagination helpers
│
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Container image definition
├── docker-compose.yml            # Run API + persistent DB volume
├── .dockerignore                 # Files excluded from Docker build
├── .gitignore
├── README.md                     # Quick start guide
└── PROJECT_STRUCTURE.md          # This file
```

**Generated at runtime (not in repo):**

| Path | When |
|------|------|
| `libraryapidb.sqlite` | Local `uvicorn` run (project root) |
| `data/libraryapidb.sqlite` | Docker volume mount |
| `.venv/` | Local virtual environment |

---

## Architecture Layers

Request flow follows a strict top-to-bottom path:

```
Client (HTTP)
    ↓
app/main.py              FastAPI app, CORS-ready, lifespan hooks
    ↓
app/api/v1/routes/*.py   Route handlers, HTTP status codes, validation
    ↓
app/schemas/*.py         Request body / response shape (Pydantic)
    ↓
app/services/*_service.py   CRUD logic, FK checks, queries
    ↓
app/models/*.py          SQLAlchemy tables & relationships
    ↓
app/db/database.py       SQLite via SQLAlchemy engine
```

**Responsibilities**

| Layer | Does | Does not |
|-------|------|----------|
| **routes** | HTTP methods, `Depends(get_db)`, 404/400 errors | Direct SQL |
| **schemas** | Validate JSON in/out | Touch database |
| **services** | Queries, commits, business rules | Know about HTTP |
| **models** | Table definitions, relationships | Validate API payloads |
| **db** | Connection, sessions | Business rules |

---

## File Reference

### `app/main.py`

- Creates `FastAPI` instance with title from settings.
- **Lifespan**: on startup, runs `Base.metadata.create_all()` to create tables if missing.
- Mounts `api_router` at `/api/v1`.
- Root `GET /` returns welcome JSON and link to `/docs`.

### `app/api/v1/api.py`

Registers routers in order: authors, books, users, posts, wall.

### `app/core/config.py`

`Settings` (Pydantic Settings) — overridable via environment or `.env`:

| Variable | Default | Purpose |
|----------|---------|---------|
| `APP_NAME` | `Library API` | OpenAPI title |
| `DATABASE_URL` | `sqlite:///./libraryapidb.sqlite` | SQLAlchemy connection |
| `SECRET_KEY` | `change-me-in-production` | Reserved for future JWT/auth |
| `ALGORITHM` | `HS256` | Reserved for JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Reserved for JWT |

### `app/core/security.py`

- `hash_password()` — bcrypt hash on user create/update.
- `verify_password()` — compare plain text to hash (ready for login).

### `app/db/base.py`

```python
Base = declarative_base()
```

All models inherit from this `Base`.

### `app/db/database.py`

- `engine` — SQLite with `check_same_thread=False` when URL is SQLite.
- `SessionLocal` — session factory.
- `get_db()` — FastAPI dependency; yields session, closes after request.

### `app/utils/helpers.py`

- `paginate_params(skip, limit)` — clamps `skip ≥ 0`, `limit` between 1 and 100.

---

## Database Schema

### Entity-relationship diagram

```mermaid
erDiagram
    authors ||--o{ books : writes
    users ||--o{ posts : creates

    authors {
        int id PK
        string name
        string bio
    }

    books {
        int id PK
        string title
        string description
        int author_id FK
    }

    users {
        int id PK
        string username UK
        string email UK
        string password
    }

    posts {
        int id PK
        string content
        int user_id FK
    }
```

### Tables

#### `authors`

| Column | Type | Notes |
|--------|------|-------|
| `id` | INTEGER | Primary key |
| `name` | STRING | Indexed |
| `bio` | STRING | Nullable |

#### `books`

| Column | Type | Notes |
|--------|------|-------|
| `id` | INTEGER | Primary key |
| `title` | STRING | Indexed |
| `description` | STRING | Nullable |
| `author_id` | INTEGER | FK → `authors.id` |

#### `users`

| Column | Type | Notes |
|--------|------|-------|
| `id` | INTEGER | Primary key |
| `username` | STRING | Unique, indexed |
| `email` | STRING | Unique, indexed |
| `password` | STRING | Bcrypt hash (never returned in API) |

#### `posts`

| Column | Type | Notes |
|--------|------|-------|
| `id` | INTEGER | Primary key |
| `content` | STRING | Post body |
| `user_id` | INTEGER | FK → `users.id` |

---

## API Endpoints

Base URL (local): `http://127.0.0.1:8000`  
Base URL (Docker): `http://localhost:7002`  
Interactive docs: `/docs` (Swagger), `/redoc` (ReDoc)

### Root

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health / welcome message |

### Authors — `/api/v1/authors`

| Method | Path | Body | Response |
|--------|------|------|----------|
| GET | `/` | — | List of authors (`skip`, `limit` query) |
| GET | `/{author_id}` | — | Single author |
| POST | `/` | `{ name, bio? }` | 201 Created |
| PUT | `/{author_id}` | `{ name?, bio? }` | Updated author |
| DELETE | `/{author_id}` | — | 204 No Content |

### Books — `/api/v1/books`

| Method | Path | Body | Response |
|--------|------|------|----------|
| GET | `/` | — | List of books |
| GET | `/{book_id}` | — | Single book |
| POST | `/` | `{ title, description?, author_id }` | 201 (400 if author missing) |
| PUT | `/{book_id}` | `{ title?, description?, author_id? }` | Updated book |
| DELETE | `/{book_id}` | — | 204 |

### Users — `/api/v1/users`

| Method | Path | Body | Response |
|--------|------|------|----------|
| GET | `/` | — | List (password excluded) |
| GET | `/{user_id}` | — | Single user |
| POST | `/` | `{ username, email, password }` | 201 (400 if duplicate) |
| PUT | `/{user_id}` | `{ username?, email?, password? }` | Updated user |
| DELETE | `/{user_id}` | — | 204 |

### Posts — `/api/v1/posts`

| Method | Path | Body | Response |
|--------|------|------|----------|
| GET | `/` | — | List of posts |
| GET | `/{post_id}` | — | Single post |
| POST | `/` | `{ content, user_id }` | 201 (400 if user missing) |
| PUT | `/{post_id}` | `{ content? }` | Updated post |
| DELETE | `/{post_id}` | — | 204 |

### Wall — `/api/v1/wall`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | All posts with `username`, newest first (`id` DESC) |

**Wall response shape:**

```json
{
  "id": 1,
  "content": "Hello wall",
  "user_id": 1,
  "username": "alice"
}
```

---

## Schemas (Pydantic)

Each domain has parallel schema types:

| Schema | Use |
|--------|-----|
| `*Base` | Shared fields |
| `*Create` | POST body |
| `*Update` | PUT body (all fields optional) |
| `*Response` | API output (`from_attributes=True`) |

Extra: `WallPostResponse` in `schemas/post.py` for the wall feed.

---

## Services (Business Logic)

| Service | Key functions |
|---------|----------------|
| `author_service` | `get_author`, `get_authors`, `create_author`, `update_author`, `delete_author` |
| `book_service` | Same CRUD; validates `author_id` exists on create/update |
| `user_service` | Same CRUD; hashes password; rejects duplicate username/email |
| `post_service` | Same CRUD; validates `user_id`; `get_wall()` joins user for username |

---

## Dependencies (`requirements.txt`)

| Package | Role |
|---------|------|
| `fastapi` | Web framework |
| `uvicorn[standard]` | ASGI server |
| `sqlalchemy` | ORM |
| `pydantic` | Validation |
| `pydantic-settings` | Config from env |
| `passlib[bcrypt]` | Password hashing |
| `python-multipart` | Form/file uploads (FastAPI) |
| `email-validator` | Email validation on user schema |

---

## Docker & Deployment

### Files

| File | Purpose |
|------|---------|
| `Dockerfile` | Python 3.12-slim, installs deps, runs uvicorn on port 8000 |
| `docker-compose.yml` | Builds `api` service, maps **7002:8000**, persistent volume |
| `.dockerignore` | Excludes `.venv`, `__pycache__`, local DB, `.git` |

### Compose service: `api`

| Setting | Value |
|---------|--------|
| Container name | `libraryapi` |
| Host port | `7002` |
| `DATABASE_URL` | `sqlite:///./data/libraryapidb.sqlite` |
| Volume | `libraryapi-data` → `/app/data` |
| Healthcheck | HTTP GET `http://127.0.0.1:8000/` inside container |

### Commands

```bash
# Build and run (detached)
docker compose up -d --build

# Logs
docker compose logs -f

# Stop
docker compose down

# Stop and remove database volume
docker compose down -v
```

### Local (without Docker)

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## Example Usage Flow

1. **Create author** — `POST /api/v1/authors`  
   `{ "name": "J.R.R. Tolkien", "bio": "English writer" }`

2. **Create book** — `POST /api/v1/books`  
   `{ "title": "The Lord of the Rings", "description": "...", "author_id": 1 }`

3. **Register user** — `POST /api/v1/users`  
   `{ "username": "alice", "email": "alice@example.com", "password": "secret" }`

4. **Create post** — `POST /api/v1/posts`  
   `{ "content": "Just finished LOTR!", "user_id": 1 }`

5. **View wall** — `GET /api/v1/wall`  
   Returns posts with usernames, sorted by newest.

---

## Design Notes & Extensions

| Topic | Current state | Possible next step |
|-------|---------------|-------------------|
| Authentication | Passwords hashed only; no login/JWT yet | Add `/auth/login`, use `SECRET_KEY` |
| Migrations | Tables via `create_all()` | Alembic for schema versions |
| CORS | Not configured | Add `CORSMiddleware` in `main.py` |
| Tests | None in repo | `pytest` + `httpx` TestClient |
| Nested responses | Books return `author_id` only | Embed `AuthorResponse` in book schema |

---

## Quick Links

| Resource | URL (Docker) |
|----------|----------------|
| API root | http://localhost:7002/ |
| Swagger UI | http://localhost:7002/docs |
| ReDoc | http://localhost:7002/redoc |
| Authors | http://localhost:7002/api/v1/authors |
| Wall | http://localhost:7002/api/v1/wall |
