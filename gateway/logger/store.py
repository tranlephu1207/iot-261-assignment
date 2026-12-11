"""Keep every bus message in a SQLite file."""

import json
from pathlib import Path
import sqlite3


SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts_ms INTEGER NOT NULL,
    topic TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS messages_topic ON messages (topic, id);
"""


class BusLog:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(path)
        self._connection.executescript(SCHEMA)

    def __enter__(self) -> "BusLog":
        return self

    def __exit__(self, *_exc) -> None:
        self.close()

    def append(self, ts_ms: int, topic: str, payload: dict) -> None:
        self._connection.execute(
            "INSERT INTO messages (ts_ms, topic, payload) VALUES (?, ?, ?)",
            (ts_ms, topic, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))),
        )

    def commit(self) -> None:
        self._connection.commit()

    def readings(self, topic: str) -> list[tuple[int, dict]]:
        rows = self._connection.execute(
            "SELECT ts_ms, payload FROM messages WHERE topic = ? ORDER BY id", (topic,)
        )
        return [(ts_ms, json.loads(payload)) for ts_ms, payload in rows]

    def count(self) -> int:
        return self._connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0]

    def close(self) -> None:
        self._connection.commit()
        self._connection.close()
