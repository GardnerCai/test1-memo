from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI(title="备忘录系统 API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memos.db")
HTML_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS memos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL DEFAULT '',
            color TEXT NOT NULL DEFAULT '',
            category TEXT NOT NULL DEFAULT '',
            starred INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    migrations = [
        "ALTER TABLE memos ADD COLUMN color TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE memos ADD COLUMN category TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE memos ADD COLUMN starred INTEGER NOT NULL DEFAULT 0",
    ]
    for sql in migrations:
        try:
            conn.execute(sql)
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()


class MemoCreate(BaseModel):
    title: str
    content: str = ""
    color: str = ""
    category: str = ""
    starred: int = 0


class MemoUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    color: Optional[str] = None
    category: Optional[str] = None
    starred: Optional[int] = None


class MemoOut(BaseModel):
    id: int
    title: str
    content: str
    color: str
    category: str
    starred: int
    created_at: str
    updated_at: str


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def serve_index():
    return FileResponse(HTML_PATH)


@app.get("/api/memos", response_model=List[MemoOut])
def list_memos():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, title, content, color, category, starred, created_at, updated_at FROM memos ORDER BY starred DESC, updated_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/memos", response_model=MemoOut, status_code=201)
def create_memo(memo: MemoCreate):
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO memos (title, content, color, category, starred) VALUES (?, ?, ?, ?, ?)",
        (memo.title, memo.content, memo.color, memo.category, memo.starred),
    )
    conn.commit()
    uid = cursor.lastrowid
    row = conn.execute(
        "SELECT id, title, content, color, category, starred, created_at, updated_at FROM memos WHERE id = ?",
        (uid,),
    ).fetchone()
    conn.close()
    return dict(row)


@app.put("/api/memos/{memo_id}", response_model=MemoOut)
def update_memo(memo_id: int, memo: MemoUpdate):
    conn = get_db()
    row = conn.execute(
        "SELECT id, title, content, color, category, starred, created_at, updated_at FROM memos WHERE id = ?",
        (memo_id,),
    ).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="备忘录不存在")
    new_title = memo.title if memo.title is not None else row["title"]
    new_content = memo.content if memo.content is not None else row["content"]
    new_color = memo.color if memo.color is not None else row["color"]
    new_category = memo.category if memo.category is not None else row["category"]
    new_starred = memo.starred if memo.starred is not None else row["starred"]
    conn.execute(
        "UPDATE memos SET title = ?, content = ?, color = ?, category = ?, starred = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (new_title, new_content, new_color, new_category, new_starred, memo_id),
    )
    conn.commit()
    row = conn.execute(
        "SELECT id, title, content, color, category, starred, created_at, updated_at FROM memos WHERE id = ?",
        (memo_id,),
    ).fetchone()
    conn.close()
    return dict(row)


@app.delete("/api/memos/{memo_id}")
def delete_memo(memo_id: int):
    conn = get_db()
    cursor = conn.execute("DELETE FROM memos WHERE id = ?", (memo_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="备忘录不存在")
    return {"detail": "删除成功"}


@app.delete("/api/memos")
def clear_memos():
    conn = get_db()
    conn.execute("DELETE FROM memos")
    conn.commit()
    conn.close()
    return {"detail": "已清空所有备忘录"}
