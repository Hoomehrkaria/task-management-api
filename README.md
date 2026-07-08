# Task Management API

A REST API for managing personal tasks, built with **FastAPI**, **SQLAlchemy**, and
**JWT authentication**. Each user can only see and manage their own tasks.

## Features

- User registration and login with hashed passwords (`passlib` / bcrypt)
- JWT-based authentication (`python-jose`)
- Full CRUD for tasks (create, read, update, delete)
- Per-user task isolation — users can only access their own tasks
- Auto-generated interactive API docs (Swagger UI / ReDoc)
- Test suite with `pytest` covering auth and task endpoints

## Tech stack

`Python` · `FastAPI` · `SQLAlchemy` · `SQLite` (swappable for PostgreSQL) · `JWT` · `pytest`

## Getting started

```bash
# 1. Clone the repo
git clone https://github.com/[your-username]/task-management-api.git
cd task-management-api

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.
Interactive docs: `http://127.0.0.1:8000/docs`

## Running tests

```bash
pytest -v
```

## API overview

| Method | Endpoint          | Description                  | Auth required |
|--------|-------------------|-------------------------------|:--:|
| POST   | `/auth/register`  | Create a new user             | ❌ |
| POST   | `/auth/login`     | Log in and receive a JWT token| ❌ |
| POST   | `/tasks`          | Create a task                 | ✅ |
| GET    | `/tasks`          | List your tasks               | ✅ |
| GET    | `/tasks/{id}`     | Get a single task             | ✅ |
| PUT    | `/tasks/{id}`     | Update a task                 | ✅ |
| DELETE | `/tasks/{id}`     | Delete a task                 | ✅ |

## Example usage

```bash
# Register
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "secret123"}'

# Login
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "secret123"}'

# Create a task (replace TOKEN with the access_token from login)
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Write README", "description": "Document the project"}'
```

## Project structure

```
task-management-api/
├── app/
│   ├── main.py        # FastAPI app & routes
│   ├── models.py       # SQLAlchemy models
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── crud.py          # Database operations
│   ├── auth.py           # Password hashing & JWT logic
│   └── database.py        # DB engine/session setup
├── tests/
│   └── test_api.py        # Pytest test suite
├── requirements.txt
└── README.md
```

## Possible improvements

- Add task due dates and priority levels
- Add pagination and filtering on `GET /tasks`
- Switch to PostgreSQL and add Docker Compose for local development
- Add refresh tokens

---
*Built as a portfolio project to demonstrate REST API design, authentication, and testing in Python.*
