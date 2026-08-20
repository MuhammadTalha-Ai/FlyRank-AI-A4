# Task Management API — Containerized Stack

FlyRank Internship — Backend Track — Assignment A4 (FlyRank-AI-A4)

## Overview & Progression

This repository (`FlyRank-AI-A4`) represents the complete evolution of the Task Management CRUD API through assignment milestones:

- **Assignment A1**: In-memory Task CRUD API
- **Assignment A2**: SQLite-backed Task CRUD API
- **Assignment A3 / A4**: PostgreSQL storage migration containerized with Docker & Docker Compose

## Core Architecture

```
Client (HTTP Requests)
       ↓
┌──────────────┐
│ API Container│ (FastAPI / Uvicorn)
└──────┬───────┘
       │ Network Host: db:5432
       ▼
┌──────────────────┐
│ DB Container     │ (PostgreSQL 16)
└──────┬───────────┘
       │ Mount: /var/lib/postgresql/data
       ▼
┌──────────────────┐
│ Persistent Volume│ (taskdata)
└──────────────────┘
```

The database connection is established using the service name `db` inside Docker Compose (`postgresql://postgres:dev@db:5432/tasks`).

## Prerequisites & Requirements

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Docker Engine & Docker Compose)
- Python 3.11+ (optional, for local development outside Docker)

> **Note**: PostgreSQL does NOT need to be installed on your host machine. The entire PostgreSQL database stack runs seamlessly inside Docker containers.

## Quick Start

```bash
git clone https://github.com/MuhammadTalha-Ai/FlyRank-AI-A4.git
cd FlyRank-AI-A4
cp .env.example .env
docker compose up
```

## Environment Configuration

Copy the example configuration to create your local `.env` file:

```bash
cp .env.example .env
```

### Environment Variables

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `POSTGRES_USER` | PostgreSQL Username | `postgres` |
| `POSTGRES_PASSWORD` | PostgreSQL Password | `dev` |
| `POSTGRES_DB` | PostgreSQL Database Name | `tasks` |
| `DATABASE_URL` | PostgreSQL Connection URI | `postgresql://postgres:dev@db:5432/tasks` |

> **Security Note**: `.env` contains actual secret credentials and is listed in `.gitignore`. Only `.env.example` is committed to source control.

To verify `.env` is ignored by Git:
```bash
git ls-files .env
# Returns empty output (not tracked)
```

## Running the Application

### Start the Stack (One Command)

```bash
docker compose up
```

Or run in detached mode:
```bash
docker compose up -d
```

On initial startup:
1. Docker Compose builds the API image from `Dockerfile`.
2. The `db` service initializes the PostgreSQL 16 container.
3. The API waits for `db` container health, initializes the `tasks` table, and automatically populates **3 initial seed tasks**.

### Stop the Stack

```bash
docker compose down
```

To stop and remove named volumes (clearing database data):
```bash
docker compose down -v
```

## API Endpoints

| Method | Endpoint | Description | Status Codes |
|--------|----------|-------------|--------------|
| GET | `/` | API Information & Storage Engine | `200` |
| GET | `/health` | API & Database Health Check | `200`, `503` |
| GET | `/tasks` | List all tasks (supports `search` & `done` filters) | `200` |
| GET | `/tasks/:id` | Get task by ID | `200`, `404` |
| POST | `/tasks` | Create a new task | `201`, `400` |
| PUT | `/tasks/:id` | Update an existing task | `200`, `400`, `404` |
| DELETE | `/tasks/:id` | Delete a task | `204`, `404` |
| GET | `/stats` | Get task completion statistics | `200` |

---

## cURL Examples

### 1. Get All Tasks
```bash
curl -i http://localhost:8000/tasks
```
**Expected Output (`HTTP 200`):**
```json
[
  {"id": 1, "title": "Learn FastAPI", "done": false},
  {"id": 2, "title": "Build CRUD API", "done": false},
  {"id": 3, "title": "Push to GitHub", "done": true}
]
```

### 2. Get Task by ID
```bash
curl -i http://localhost:8000/tasks/1
```
**Expected Output (`HTTP 200`):**
```json
{"id": 1, "title": "Learn FastAPI", "done": false}
```

### 3. Create a Task
```bash
curl -i -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn Docker Compose"}'
```
**Expected Output (`HTTP 201`):**
```json
{"id": 4, "title": "Learn Docker Compose", "done": false}
```

### 4. Update a Task
```bash
curl -i -X PUT http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"title":"Learn FastAPI deeply","done":true}'
```
**Expected Output (`HTTP 200`):**
```json
{"id": 1, "title": "Learn FastAPI deeply", "done": true}
```

### 5. Delete a Task
```bash
curl -i -X DELETE http://localhost:8000/tasks/1
```
**Expected Output (`HTTP 204`):** *(Empty response body)*

---

## Database Inspection via PSQL

You can inspect the PostgreSQL database directly inside the running container using `psql`:

```bash
docker compose exec db psql -U postgres -d tasks
```

Inside the `psql` shell:

```sql
-- List tables
\dt

-- Query all tasks
SELECT * FROM tasks;

-- Count total tasks
SELECT COUNT(*) FROM tasks;

-- Exit psql shell
\q
```

---

## Data Persistence Verification

Data persistence is managed via the named Docker volume `taskdata` mapped to `/var/lib/postgresql/data`.

To verify data persistence:
1. Start the stack: `docker compose up`
2. Create a new task via `POST /tasks`.
3. Stop the stack: `docker compose down`
4. Restart the stack: `docker compose up`
5. Fetch tasks via `GET /tasks`.
6. Confirm the newly created task still exists.

---

## Database Verification Screenshots

> [!NOTE]
> **Manual Step Required**: Capture PostgreSQL data screenshot for README.
> Execute `docker compose exec db psql -U postgres -d tasks -c "SELECT * FROM tasks;"` in your terminal and place the screenshot image inside `screenshots/psql_verification.png`.

---

## Automated Testing

Run unit tests locally (requires environment variables set or local test database):

```bash
pytest -v
```
