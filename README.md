# Task Management API

A simple CRUD (Create, Read, Update, Delete) API built using FastAPI.

## Features

- Get all tasks
- Get task by ID
- Create a task
- Update a task
- Delete a task
- Swagger UI Documentation

## Technologies Used

- Python
- FastAPI
- Uvicorn

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/task-api.git

cd task-api

pip install -r requirements.txt

uvicorn main:app --reload
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | API Information |
| GET | /health | Health Check |
| GET | /tasks | Get All Tasks |
| GET | /tasks/{task_id} | Get Task by ID |
| POST | /tasks | Create Task |
| PUT | /tasks/{task_id} | Update Task |
| DELETE | /tasks/{task_id} | Delete Task |

## Swagger

Open

http://127.0.0.1:8000/docs

Screenshot

![Swagger](screenshots/swagger.png)

## Example Request

POST /tasks

```json
{
    "title":"Learn FastAPI"
}
```

Example Response

```json
{
    "id":4,
    "title":"Learn FastAPI",
    "done":false
}
```
