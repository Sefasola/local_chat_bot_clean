import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Optional
from datetime import datetime


class ChatHistoryDB:
    def __init__(self, host: str, database: str, user: str, password: str, port: int = 5432):
        self.conn = psycopg2.connect(
            host=host,
            database=database,
            user=user,
            password=password,
            port=port
        )
        self.conn.autocommit = True
        self._ensure_tables()

    def _ensure_tables(self):
        with self.conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id SERIAL PRIMARY KEY,
                    chat_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS reminder_status (
                    chat_id TEXT PRIMARY KEY,
                    last_reminder_at TIMESTAMPTZ NOT NULL
                );
            """)

    def save_message(self, chat_id: str, role: str, content: str) -> bool:
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO chat_history (chat_id, role, content) VALUES (%s, %s, %s)",
                    (chat_id, role, content)
                )
            return True
        except Exception as e:
            print(f"[ChatHistoryDB] save_message hatası: {e}")
            return False

    def get_recent_messages(self, chat_id: str, limit: int = 6) -> List[Dict[str, str]]:
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT role, content, created_at
                    FROM chat_history
                    WHERE chat_id = %s
                    ORDER BY created_at DESC
                    LIMIT %s
                    """,
                    (chat_id, limit)
                )
                rows = cur.fetchall() or []
            rows.reverse()
            return rows
        except Exception as e:
            print(f"[ChatHistoryDB] get_recent_messages hatası: {e}")
            return []

    def get_last_user_message_time(self, chat_id: str) -> Optional[datetime]:
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT created_at
                    FROM chat_history
                    WHERE chat_id = %s AND role = 'user'
                    ORDER BY created_at DESC
                    LIMIT 1
                    """,
                    (chat_id,)
                )
                row = cur.fetchone()
            return row[0] if row else None
        except Exception as e:
            print(f"[ChatHistoryDB] get_last_user_message_time hatası: {e}")
            return None

    def get_inactive_chats(self, threshold_minutes: int = 60) -> List[str]:
        try:
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    WITH last_msg AS (
                        SELECT DISTINCT ON (chat_id)
                               chat_id, role, created_at
                        FROM chat_history
                        ORDER BY chat_id, created_at DESC
                    )
                    SELECT lm.chat_id
                    FROM last_msg lm
                    WHERE lm.role = 'assistant'
                      AND lm.created_at < NOW() - INTERVAL %s
                      AND NOT EXISTS (
                          SELECT 1 FROM reminder_status rs
                          WHERE rs.chat_id = lm.chat_id
                            AND rs.last_reminder_at >= lm.created_at
                      );
                    """,
                    (f"{threshold_minutes} minutes",)
                )
                rows = cur.fetchall() or []
            return [r["chat_id"] for r in rows]
        except Exception as e:
            print(f"[ChatHistoryDB] get_inactive_chats hatası: {e}")
            return []

    def mark_reminder_sent(self, chat_id: str) -> bool:
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO reminder_status (chat_id, last_reminder_at)
                    VALUES (%s, NOW())
                    ON CONFLICT (chat_id)
                    DO UPDATE SET last_reminder_at = EXCLUDED.last_reminder_at
                    """,
                    (chat_id,)
                )
            return True
        except Exception as e:
            print(f"[ChatHistoryDB] mark_reminder_sent hatası: {e}")
            return False

    def close(self):
        try:
            if self.conn:
                self.conn.close()
        except Exception:
            pass
