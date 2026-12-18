import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "studymind.db"


def init_db() -> None:
    """Создает базу данных и таблицы, если их еще нет"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                document_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                passed_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
        """)


def save_document(user_id: int, file_name: str) -> None:
    """Сохраняет информацию о загруженном документе"""
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("INSERT INTO documents (user_id, file_name) VALUES (?, ?)", (user_id, file_name))


def save_test_result(user_id: int, document_name: str, score: int, total: int) -> None:
    """Сохраняет результат пройденного теста"""
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            "INSERT INTO test_results  (user_id, document_name, score, total) VALUES (?, ?, ?, ?)",
            (user_id, document_name, score, total),
        )


def get_recent_results(user_id: int, limit: int = 5) -> list[tuple]:
    """Возвращает последние результаты тестов пользователя"""
    with sqlite3.connect(DB_PATH) as connection:
        return connection.execute(
            "SELECT document_name, score, total, datetime(passed_at, 'localtime') "
            "FROM test_results WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()


def get_recent_documents(user_id: int, limit: int = 5) -> list[tuple]:
    """Возвращает последние файлы пользователя"""
    with sqlite3.connect(DB_PATH) as connection:
        return connection.execute(
            "SELECT file_name, datetime(uploaded_at, 'localtime') "
            "FROM documents WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
