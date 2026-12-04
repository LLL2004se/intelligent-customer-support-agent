from datetime import datetime, timedelta, timezone
from app.db import connect, init_db

def seed_data(reset=False):
    init_db()
    with connect() as c:
        if reset:
            for t in ("messages","approvals","audit_logs","conversations","orders","customers"):
                c.execute(f"DELETE FROM {t}")
        if c.execute("SELECT COUNT(*) FROM customers").fetchone()[0]:
            return
        for i in range(1, 21):
            c.execute("INSERT INTO customers VALUES(?,?,?)",
                      (f"CUST-{i:04d}", f"Customer {i}", f"customer{i}@example.test"))
        statuses = ["processing", "shipped", "out_for_delivery", "delivered", "cancelled"]
        items = ["Wireless Mouse", "Mechanical Keyboard", "USB-C Hub", "Monitor Stand", "Webcam"]
        for i in range(1, 101):
            customer_num = ((i - 1) % 20) + 1
            status = statuses[(i - 1) % len(statuses)]
            created = datetime.now(timezone.utc) - timedelta(days=(i % 25) + 1)
            delivered = (created + timedelta(days=3)).isoformat() if status == "delivered" else None
            tracking = {"processing":"Order received; preparing shipment","shipped":"Package handed to carrier",
                        "out_for_delivery":"Package is out for delivery","delivered":"Package delivered",
                        "cancelled":"Order cancelled"}[status]
            c.execute("INSERT INTO orders VALUES(?,?,?,?,?,?,?,?)",
                (f"ORD-{i:04d}", f"CUST-{customer_num:04d}", items[(i-1)%5],
                 float(25 + (i*17)%350), status, tracking, created.isoformat(), delivered))
