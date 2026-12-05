import sqlite3
from .config import DB_PATH

SCHEMA = '''
CREATE TABLE IF NOT EXISTS documents (
 id TEXT PRIMARY KEY, title TEXT NOT NULL, jurisdiction TEXT NOT NULL,
 jurisdiction_name TEXT NOT NULL, source_type TEXT NOT NULL, issuer TEXT NOT NULL,
 source_url TEXT NOT NULL, language TEXT NOT NULL DEFAULT 'en', publication_date TEXT,
 effective_from TEXT, effective_to TEXT, status TEXT NOT NULL DEFAULT 'pending_review',
 provenance_hash TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS chunks (
 id INTEGER PRIMARY KEY AUTOINCREMENT, document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 chunk_index INTEGER NOT NULL, text TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_documents_jurisdiction ON documents(jurisdiction);
CREATE INDEX IF NOT EXISTS idx_chunks_document ON chunks(document_id);
'''

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    return conn

def initialize():
    with connect() as conn:
        conn.executescript(SCHEMA)

def document_count():
    with connect() as conn:
        return conn.execute('SELECT COUNT(*) FROM documents').fetchone()[0]
