import sqlite3
from datetime import datetime
import json
import os

# Ensure model directory exists
os.makedirs("database", exist_ok=True)
DB_PATH = "database/anomaly_logs.db"

# =====================================================
# Initialize SQLite database
# =====================================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS api_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            log_data TEXT,
            prediction TEXT
        )
    """)
    conn.commit()
    conn.close()

# =====================================================
# Insert a log entry (called from main.py)
# =====================================================
def insert_log(log_data: dict, prediction: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    timestamp = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO api_logs (timestamp, log_data, prediction) VALUES (?, ?, ?)",
        (timestamp, json.dumps(log_data), prediction)
    )
    conn.commit()
    conn.close()

# =====================================================
# Fetch logs (optional API endpoint)
# =====================================================
def fetch_logs(limit: int = 20):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM api_logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()

    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "timestamp": row[1],
            "log_data": json.loads(row[2]),
            "prediction": row[3]
        })
    return result


# =====================================================
# Run once to initialize database if needed
# =====================================================
if __name__ == "__main__":
    init_db()
    print("✅ SQLite database initialized at:", DB_PATH)
