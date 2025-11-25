import sqlite3
from contextlib import contextmanager

def init_db(path='claims.db'):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS envelopes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        provider TEXT,
        columns TEXT,
        seen_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        mapping_confirmed INTEGER DEFAULT 0
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS mappings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        envelope_id INTEGER,
        mapping_json TEXT,
        confirmed INTEGER DEFAULT 0,
        reviewed_by TEXT,
        reviewed_at DATETIME,
        FOREIGN KEY(envelope_id) REFERENCES envelopes(id)
    )''')
    conn.commit()
    conn.close()

@contextmanager
def db_session(path='claims.db'):
    conn = sqlite3.connect(path)
    try:
        yield conn
    finally:
        conn.commit()
        conn.close()



