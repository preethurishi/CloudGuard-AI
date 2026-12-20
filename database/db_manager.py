
import sqlite3
import os
from datetime import datetime

DATABASE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "database",
    "cloudguard.db"
)


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_event(event_type, message):
    connection = get_connection()
    cursor = connection.cursor()

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute("""
        INSERT INTO events (event_type, message, timestamp)
        VALUES (?, ?, ?)
    """, (event_type, message, timestamp))

    connection.commit()
    connection.close()


def get_events():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT event_type, message, timestamp
        FROM events
        ORDER BY id DESC
        LIMIT 50
    """)

    rows = cursor.fetchall()
    connection.close()

    return [
        {
            "event_type": row[0],
            "message": row[1],
            "timestamp": row[2]
        }
        for row in rows
    ]
