import sqlite3
from collections.abc import Generator
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "busan_tourism.db"


def get_db() -> Generator[sqlite3.Connection, None, None]:
    if not DB_PATH.exists():
        raise RuntimeError(
            f"SQLite DB를 찾을 수 없습니다: {DB_PATH}"
        )

    connection = sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
    )

    connection.row_factory = sqlite3.Row

    try:
        yield connection
    finally:
        connection.close()