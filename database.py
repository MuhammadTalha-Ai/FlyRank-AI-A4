import os
import time
import psycopg
from psycopg.rows import dict_row
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:dev@localhost:5432/tasks")

def get_db_connection():
    """Establish and return a PostgreSQL connection with dictionary row factory."""
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

def init_db(max_retries: int = 10, retry_delay: float = 2.0) -> None:
    """Initialize PostgreSQL table and populate seed data if empty, with connection retry logic."""
    conn = None
    for attempt in range(1, max_retries + 1):
        try:
            conn = get_db_connection()
            break
        except Exception as e:
            if attempt == max_retries:
                raise e
            time.sleep(retry_delay)

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        id SERIAL PRIMARY KEY,
                        title TEXT NOT NULL,
                        done BOOLEAN NOT NULL DEFAULT FALSE
                    );
                """)
                
                # Check existing count for idempotent seeding
                cur.execute("SELECT COUNT(*) AS total FROM tasks;")
                count_res = cur.fetchone()
                count = count_res["total"] if count_res else 0
                
                if count == 0:
                    cur.executemany(
                        "INSERT INTO tasks (title, done) VALUES (%s, %s);",
                        [
                            ("Learn FastAPI", False),
                            ("Build CRUD API", False),
                            ("Push to GitHub", True)
                        ]
                    )
    finally:
        if conn:
            conn.close()

def get_all_tasks(search: Optional[str] = None, done: Optional[bool] = None) -> List[Dict[str, Any]]:
    """Retrieve tasks with optional search keyword and done filter."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            query = "SELECT id, title, done FROM tasks WHERE 1=1"
            params: List[Any] = []
            
            if search:
                query += " AND title ILIKE %s"
                params.append(f"%{search}%")
                
            if done is not None:
                query += " AND done = %s"
                params.append(done)
                
            query += " ORDER BY id ASC;"
            
            cur.execute(query, params)
            rows = cur.fetchall()
            return list(rows)
    finally:
        conn.close()

def get_task_by_id(task_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve a single task by ID using parameterized query."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, done FROM tasks WHERE id = %s;", (task_id,))
            return cur.fetchone()
    finally:
        conn.close()

def create_task(title: str) -> Dict[str, Any]:
    """Insert a new task into the database using parameterized query."""
    conn = get_db_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO tasks (title, done) VALUES (%s, FALSE) RETURNING id, title, done;",
                    (title,)
                )
                return cur.fetchone()
    finally:
        conn.close()

def update_task(task_id: int, title: str, done: bool) -> Optional[Dict[str, Any]]:
    """Update an existing task in the database using parameterized query."""
    conn = get_db_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE tasks SET title = %s, done = %s WHERE id = %s RETURNING id, title, done;",
                    (title, done, task_id)
                )
                return cur.fetchone()
    finally:
        conn.close()

def delete_task(task_id: int) -> bool:
    """Delete a task from the database by ID using parameterized query."""
    conn = get_db_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM tasks WHERE id = %s;", (task_id,))
                return cur.rowcount > 0
    finally:
        conn.close()

def get_task_stats() -> Dict[str, Any]:
    """Retrieve task statistics from the database using aggregation queries."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(*) as total,
                    COALESCE(SUM(CASE WHEN done = TRUE THEN 1 ELSE 0 END), 0) as completed,
                    COALESCE(SUM(CASE WHEN done = FALSE THEN 1 ELSE 0 END), 0) as pending
                FROM tasks;
            """)
            row = cur.fetchone()
            return {
                "total": int(row["total"]) if row and row["total"] is not None else 0,
                "completed": int(row["completed"]) if row and row["completed"] is not None else 0,
                "pending": int(row["pending"]) if row and row["pending"] is not None else 0
            }
    finally:
        conn.close()
