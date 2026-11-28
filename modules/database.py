import sqlite3
import os

DB_PATH = os.path.join("data", "testing_platform.db")

def init_db():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS healing_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            failed_selector TEXT,
            healed_selector TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_healing_logs(logs: list[dict]):
    if not logs:
        return
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    for log in logs:
        cursor.execute(
            "INSERT INTO healing_logs (failed_selector, healed_selector, timestamp) VALUES (?, ?, ?)",
            (log["failed_selector"], log["healed_selector"], log["timestamp"])
        )
    conn.commit()
    conn.close()

def fetch_all_healing_logs() -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT failed_selector, healed_selector, timestamp FROM healing_logs ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [{"failed_selector": r[0], "healed_selector": r[1], "timestamp": r[2]} for r in rows]