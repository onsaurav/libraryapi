# Library API

FastAPI REST API with SQLite (`libraryapidb.sqlite`).

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

## Run

From the project root:

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs

## Endpoints (prefix `/api/v1`)

| Resource | Methods |
|----------|---------|
| `/authors` | GET, POST, GET/{id}, PUT/{id}, DELETE/{id} |
| `/books` | GET, POST, GET/{id}, PUT/{id}, DELETE/{id} |
| `/users` | GET, POST, GET/{id}, PUT/{id}, DELETE/{id} |
| `/posts` | GET, POST, GET/{id}, PUT/{id}, DELETE/{id} |
| `/wall` | GET — posts with usernames, newest first |

## Docker

**Docker Compose (recommended):**

```bash
docker compose up --build
```

API at http://localhost:7002 — SQLite is stored in a Docker volume (`libraryapi-data`).

Stop: `docker compose down`  
Remove data: `docker compose down -v`

**Docker only:**

```bash
docker build -t libraryapi .
docker run -p 7002:8000 -e DATABASE_URL=sqlite:///./data/libraryapidb.sqlite -v libraryapi-data:/app/data libraryapi
```

## Example flow

1. `POST /api/v1/authors` — create an author
2. `POST /api/v1/books` — create a book with `author_id`
3. `POST /api/v1/users` — register a user
4. `POST /api/v1/posts` — create a post with `user_id`
5. `GET /api/v1/wall` — view the feed
