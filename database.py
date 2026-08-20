import sqlite3
from typing import List, Dict, Any, Optional

DB_PATH = "tasks.db"

def get_db_connection() -> sqlite3.Connection:
    """Establish and return a database connection with dictionary-like row access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    """Initialize the SQLite database table and populate seed data if empty."""
    conn = get_db_connection()
    try:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    done INTEGER NOT NULL DEFAULT 0
                )
            """)
            
            # Check existing count for idempotent seeding
            cursor = conn.execute("SELECT COUNT(*) FROM tasks")
            count = cursor.fetchone()[0]
            
            if count == 0:
                # Initial seed data wrapped in a transaction
                conn.executemany(
                    "INSERT INTO tasks (title, done) VALUES (?, ?)",
                    [
                        ("Learn FastAPI", 0),
                        ("Build CRUD API", 0),
                        ("Push to GitHub", 1)
                    ]
                )
    finally:
        conn.close()

def row_to_task(row: sqlite3.Row) -> Dict[str, Any]:
    """Convert a database row into a API response task dictionary."""
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"])
    }

def get_all_tasks(search: Optional[str] = None, done: Optional[bool] = None) -> List[Dict[str, Any]]:
    """Retrieve tasks with optional search keyword and done filter."""
    conn = get_db_connection()
    try:
        query = "SELECT id, title, done FROM tasks WHERE 1=1"
        params: List[Any] = []
        
        if search:
            query += " AND title LIKE ?"
            params.append(f"%{search}%")
            
        if done is not None:
            query += " AND done = ?"
            params.append(1 if done else 0)
            
        query += " ORDER BY id ASC"
        
        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        return [row_to_task(row) for row in rows]
    finally:
        conn.close()

def get_task_by_id(task_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve a single task by ID using parameterized query."""
    conn = get_db_connection()
    try:
        cursor = conn.execute("SELECT id, title, done FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if row:
            return row_to_task(row)
        return None
    finally:
        conn.close()

def create_task(title: str) -> Dict[str, Any]:
    """Insert a new task into the database using parameterized query."""
    conn = get_db_connection()
    try:
        with conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title, done) VALUES (?, 0)",
                (title,)
            )
            new_id = cursor.lastrowid
        return {
            "id": new_id,
            "title": title,
            "done": False
        }
    finally:
        conn.close()

def update_task(task_id: int, title: str, done: bool) -> Optional[Dict[str, Any]]:
    """Update an existing task in the database using parameterized query."""
    conn = get_db_connection()
    try:
        with conn:
            cursor = conn.execute(
                "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
                (title, 1 if done else 0, task_id)
            )
            if cursor.rowcount == 0:
                return None
        return {
            "id": task_id,
            "title": title,
            "done": done
        }
    finally:
        conn.close()

def delete_task(task_id: int) -> bool:
    """Delete a task from the database by ID using parameterized query."""
    conn = get_db_connection()
    try:
        with conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cursor.rowcount > 0
    finally:
        conn.close()

def get_task_stats() -> Dict[str, Any]:
    """Retrieve task statistics from the database using aggregation queries."""
    conn = get_db_connection()
    try:
        cursor = conn.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN done = 1 THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN done = 0 THEN 1 ELSE 0 END) as pending
            FROM tasks
        """)
        row = cursor.fetchone()
        return {
            "total": row["total"] or 0,
            "completed": row["completed"] or 0,
            "pending": row["pending"] or 0
        }
    finally:
        conn.close()
