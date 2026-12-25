import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "translations.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            mode TEXT,
            source_lang TEXT,
            target_lang TEXT,
            source_text TEXT,
            translated_text TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_translation(mode, source_lang, target_lang, source_text, translated_text):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO history (timestamp, mode, source_lang, target_lang, source_text, translated_text) VALUES (?, ?, ?, ?, ?, ?)",
        (ts, mode, source_lang, target_lang, source_text, translated_text)
    )
    conn.commit()
    conn.close()

def get_history(search_query=""):
    conn = sqlite3.connect(DB_NAME)
    if search_query.strip():
        query = f"%{search_query.strip()}%"
        df = pd.read_sql_query(
            "SELECT * FROM history WHERE source_text LIKE ? OR translated_text LIKE ? OR target_lang LIKE ? ORDER BY id DESC",
            conn,
            params=(query, query, query)
        )
    else:
        df = pd.read_sql_query("SELECT * FROM history ORDER BY id DESC", conn)
    conn.close()
    return df

def clear_history():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM history")
    conn.commit()
    conn.close()
