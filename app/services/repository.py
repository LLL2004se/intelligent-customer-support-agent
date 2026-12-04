import json
from datetime import datetime, timezone
from app.db import connect

def now():
    return datetime.now(timezone.utc).isoformat()

def audit(event, details, conversation_id=None, customer_id=None):
    with connect() as c:
        c.execute("INSERT INTO audit_logs(conversation_id,customer_id,event,details,created_at) VALUES(?,?,?,?,?)",
                  (conversation_id, customer_id, event, json.dumps(details), now()))

def get_order(order_id):
    with connect() as c:
        r = c.execute("SELECT * FROM orders WHERE order_id=?", (order_id,)).fetchone()
        return dict(r) if r else None

def get_conversation(cid):
    with connect() as c:
        r = c.execute("SELECT * FROM conversations WHERE conversation_id=?", (cid,)).fetchone()
        return dict(r) if r else None

def save_conversation(cid, customer_id, state):
    with connect() as c:
        c.execute("INSERT INTO conversations VALUES(?,?,?,?) ON CONFLICT(conversation_id) DO UPDATE SET "
                  "state_json=excluded.state_json,updated_at=excluded.updated_at",
                  (cid, customer_id, json.dumps(state), now()))

def add_message(cid, role, content):
    with connect() as c:
        c.execute("INSERT INTO messages(conversation_id,role,content,created_at) VALUES(?,?,?,?)",
                  (cid, role, content, now()))

def history(cid, limit=12):
    with connect() as c:
        rows = c.execute("SELECT role,content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?",
                         (cid, limit)).fetchall()
        return [dict(r) for r in reversed(rows)]

def list_approvals(status=None):
    with connect() as c:
        q = "SELECT * FROM approvals ORDER BY created_at DESC"
        rows = c.execute(q).fetchall() if status is None else c.execute(
            "SELECT * FROM approvals WHERE status=? ORDER BY created_at DESC", (status,)).fetchall()
        return [dict(r) for r in rows]

def list_audit(limit=100):
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()]
