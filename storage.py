import sqlite3
from contextlib import closing

import numpy as np

DB_FILE = "docqa.db"


def _connect():
    con = sqlite3.connect(DB_FILE)
    con.execute(
        "CREATE TABLE IF NOT EXISTS chunks ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "page INTEGER, text TEXT, vector BLOB)"
    )
    return con


def save(chunks, vectors):
    """Replace whatever is stored with this document's chunks and vectors."""
    with closing(_connect()) as con:
        con.execute("DELETE FROM chunks")
        con.executemany(
            "INSERT INTO chunks (page, text, vector) VALUES (?, ?, ?)",
            [(c["page"], c["text"], np.asarray(v, dtype=np.float32).tobytes())
             for c, v in zip(chunks, vectors)],
        )
        con.commit()


def load():
    """Return (chunks, vectors). Both are empty if nothing is stored."""
    with closing(_connect()) as con:
        rows = con.execute(
            "SELECT page, text, vector FROM chunks ORDER BY id"
        ).fetchall()
    if not rows:
        return [], None
    chunks = [{"page": page, "text": text} for page, text, _ in rows]
    vectors = np.vstack([np.frombuffer(blob, dtype=np.float32) for _, _, blob in rows])
    return chunks, vectors