from contextlib import asynccontextmanager
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Response, Query
from pydantic import BaseModel, Field

import database

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database schema and seed data on startup
    database.init_db()
    yield

app = FastAPI(
    title="Task Management API",
    description="A simple CRUD API built with FastAPI and PostgreSQL storage for FlyRank Internship Week 1 Assignment A3.",
    version="3.0.0",
    lifespan=lifespan
)

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    title: str
    done: bool

@app.get("/", summary="API Information")
def root():
    return {
        "name": "Task API",
        "version": "3.0",
        "storage": "PostgreSQL",
        "endpoints": ["/tasks", "/stats"]
    }

@app.get("/health", summary="Health Check")
def health():
    try:
        conn = database.get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
        conn.close()
        return {"status": "ok", "db": "ok"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database connection error: {str(e)}")

@app.get("/tasks", summary="Get All Tasks")
def get_tasks(
    search: Optional[str] = Query(None, description="Search tasks by title keyword"),
    done: Optional[bool] = Query(None, description="Filter tasks by completion status")
):
    return database.get_all_tasks(search=search, done=done)

@app.get("/stats", summary="Get Task Statistics")
def get_stats():
    return database.get_task_stats()

@app.get("/tasks/{task_id}", summary="Get Task By ID")
def get_task(task_id: int):
    task = database.get_task_by_id(task_id)
    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    return task

@app.post("/tasks", status_code=201, summary="Create New Task")
def create_task(task: TaskCreate):
    if not task.title or task.title.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Title cannot be empty"
        )
    return database.create_task(task.title.strip())

@app.put("/tasks/{task_id}", summary="Update Task")
def update_task(task_id: int, updated_task: TaskUpdate):
    if not updated_task.title or updated_task.title.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Title cannot be empty"
        )
    task = database.update_task(task_id, updated_task.title.strip(), updated_task.done)
    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    return task

@app.delete("/tasks/{task_id}", status_code=204, summary="Delete Task")
def delete_task(task_id: int):
    success = database.delete_task(task_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )
    return Response(status_code=204)