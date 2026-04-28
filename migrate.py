import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / 'database' / 'diary.db'


def migrate():
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ── users ──────────────────────────────────────────────────────────
    cursor.execute("PRAGMA table_info(users)")
    user_cols = {row[1] for row in cursor.fetchall()}

    for col_name, col_type in [
        ("bio",            "TEXT"),
        ("location",       "VARCHAR(100)"),
        ("birthday",       "VARCHAR(20)"),
        ("is_admin",       "BOOLEAN DEFAULT 0"),
        ("gemini_api_key", "VARCHAR(200)"),
    ]:
        if col_name not in user_cols:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
            print(f"✅ users: додано {col_name}")
        else:
            print(f"⏭ users: {col_name} вже є")

    # ── chat_sessions ──────────────────────────────────────────────────
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='chat_sessions'")
    if not cursor.fetchone():
        cursor.execute("""
            CREATE TABLE chat_sessions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title      VARCHAR(100) NOT NULL DEFAULT 'Новий чат',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ Таблиця chat_sessions створена")
    else:
        print("⏭ chat_sessions вже є")

    # ── chat_messages ──────────────────────────────────────────────────
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='chat_messages'")
    if not cursor.fetchone():
        cursor.execute("""
            CREATE TABLE chat_messages (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
                role       VARCHAR(10) NOT NULL,
                content    TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ Таблиця chat_messages створена")
    else:
        print("⏭ chat_messages вже є")

    conn.commit()
    conn.close()
    print("\n✅ Міграція завершена!")


if __name__ == '__main__':
    migrate()