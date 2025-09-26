# db.py
import sqlite3
from typing import List, Tuple, Optional
from config import DB_PATH

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS forwards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        src_chat TEXT NOT NULL,
        dst_chat TEXT NOT NULL,
        filter_text TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS subs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        src_chat TEXT NOT NULL
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS config (
        key TEXT PRIMARY KEY,
        value TEXT
    )""")
    conn.commit()
    conn.close()

def execute(query: str, params: tuple = (), fetch: bool = False):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(query, params)
    res = cur.fetchall() if fetch else None
    conn.commit()
    conn.close()
    return res

# forwards
def add_forward(src: str, dst: str, filt: Optional[str]):
    execute("INSERT INTO forwards (src_chat, dst_chat, filter_text) VALUES (?, ?, ?)", (src, dst, filt))

def list_forwards() -> List[Tuple]:
    return execute("SELECT id, src_chat, dst_chat, filter_text FROM forwards", fetch=True) or []

def remove_forward(fid: int):
    execute("DELETE FROM forwards WHERE id = ?", (fid,))

def get_all_forwards() -> List[Tuple[str, str, Optional[str]]]:
    return execute("SELECT src_chat, dst_chat, filter_text FROM forwards", fetch=True) or []

# subs
def add_sub(src: str):
    execute("INSERT INTO subs (src_chat) VALUES (?)", (src,))

def list_subs() -> List[Tuple]:
    return execute("SELECT id, src_chat FROM subs", fetch=True) or []

def remove_sub(sid: int):
    execute("DELETE FROM subs WHERE id = ?", (sid,))

# config
def set_config(key: str, value: str):
    execute("INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)", (key, value))

def get_config(key: str) -> Optional[str]:
    r = execute("SELECT value FROM config WHERE key = ?", (key,), fetch=True)
    return r[0][0] if r else None
