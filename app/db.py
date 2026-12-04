import sqlite3
from pathlib import Path
from app.config import DATABASE_PATH

def connect():
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS customers(customer_id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS orders(order_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, item TEXT NOT NULL,
          amount REAL NOT NULL, status TEXT NOT NULL, tracking_status TEXT NOT NULL, created_at TEXT NOT NULL,
          delivered_at TEXT, FOREIGN KEY(customer_id) REFERENCES customers(customer_id));
        CREATE TABLE IF NOT EXISTS conversations(conversation_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
          state_json TEXT NOT NULL DEFAULT '{}', updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL,
          role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS approvals(approval_id TEXT PRIMARY KEY, conversation_id TEXT NOT NULL,
          customer_id TEXT NOT NULL, order_id TEXT NOT NULL, action TEXT NOT NULL, status TEXT NOT NULL,
          idempotency_key TEXT NOT NULL UNIQUE, reason TEXT NOT NULL, created_at TEXT NOT NULL, decided_at TEXT);
        CREATE TABLE IF NOT EXISTS audit_logs(id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT,
          customer_id TEXT, event TEXT NOT NULL, details TEXT NOT NULL, created_at TEXT NOT NULL);
        """)
