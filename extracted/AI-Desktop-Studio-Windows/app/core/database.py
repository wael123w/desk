"""
AI Desktop Studio — SQLite Persistence Layer
Manages local project databases, generation history, provider keys, and settings.
"""

import sqlite3
import json
from contextlib import contextmanager
from datetime import datetime
from typing import List, Dict, Any, Optional
from .config import DB_PATH
from .security import vault


class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        self.init_db()

    @contextmanager
    def get_connection(self):
        """Return a SQLite connection that is always closed after use.

        sqlite3.Connection.__exit__ commits/rolls back a transaction but does
        not close the connection. Using a contextmanager here prevents Windows
        from keeping the database file locked after each operation, which is
        especially important for tests, temporary databases, and app shutdown.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        except Exception:
            conn.rollback()
            raise
        else:
            conn.commit()
        finally:
            conn.close()

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                files_json TEXT NOT NULL,
                prompt TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id TEXT PRIMARY KEY,
                tool_type TEXT NOT NULL,
                title TEXT NOT NULL,
                prompt TEXT NOT NULL,
                result_data TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS ai_providers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                provider_type TEXT NOT NULL,
                encrypted_api_key TEXT,
                base_url TEXT,
                model TEXT NOT NULL,
                is_active INTEGER DEFAULT 0,
                updated_at TEXT NOT NULL
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """)

    # --- Project Operations ---
    def save_project(self, project_id: str, name: str, description: str, files: dict, prompt: str):
        now = datetime.utcnow().isoformat()
        files_json = json.dumps(files)
        with self.get_connection() as conn:
            conn.execute("""
            INSERT INTO projects (id, name, description, files_json, prompt, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,
                description=excluded.description,
                files_json=excluded.files_json,
                prompt=excluded.prompt,
                updated_at=excluded.updated_at
            """, (project_id, name, description, files_json, prompt, now, now))

    def get_all_projects(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM projects ORDER BY updated_at DESC").fetchall()
            return [{
                "id": row["id"],
                "name": row["name"],
                "description": row["description"],
                "files": json.loads(row["files_json"]),
                "prompt": row["prompt"],
                "createdAt": row["created_at"],
                "updatedAt": row["updated_at"],
            } for row in rows]

    def delete_project(self, project_id: str):
        with self.get_connection() as conn:
            conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))

    # --- History Operations ---
    def add_history_entry(self, item_id: str, tool_type: str, title: str, prompt: str, result_data: dict):
        now = datetime.utcnow().isoformat()
        with self.get_connection() as conn:
            conn.execute("""
            INSERT INTO history (id, tool_type, title, prompt, result_data, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (item_id, tool_type, title, prompt, json.dumps(result_data), now))

    def get_all_history(self, tool_filter: Optional[str] = None, search_query: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            query = "SELECT * FROM history WHERE 1=1"
            params = []
            if tool_filter and tool_filter.lower() != "all":
                query += " AND tool_type = ?"
                params.append(tool_filter.lower())
            if search_query:
                query += " AND (prompt LIKE ? OR title LIKE ?)"
                params.extend([f"%{search_query}%", f"%{search_query}%"])
            query += " ORDER BY created_at DESC"
            rows = conn.execute(query, params).fetchall()
            items = []
            for row in rows:
                try:
                    res_obj = json.loads(row["result_data"])
                except Exception:
                    res_obj = {}
                items.append({
                    "id": row["id"],
                    "tool": row["tool_type"],
                    "title": row["title"],
                    "prompt": row["prompt"],
                    "result": res_obj,
                    "createdAt": row["created_at"],
                })
            return items

    def delete_history_item(self, item_id: str):
        with self.get_connection() as conn:
            conn.execute("DELETE FROM history WHERE id = ?", (item_id,))

    def clear_history(self):
        with self.get_connection() as conn:
            conn.execute("DELETE FROM history")

    # --- AI Provider Operations (Encrypted) ---
    def save_provider(self, provider_id: str, name: str, provider_type: str, api_key: str, model: str, base_url: str = "", is_active: bool = False):
        enc_key = vault.encrypt_secret(api_key) if api_key else ""
        now = datetime.utcnow().isoformat()
        with self.get_connection() as conn:
            if is_active:
                conn.execute("UPDATE ai_providers SET is_active = 0")
            conn.execute("""
            INSERT INTO ai_providers (id, name, provider_type, encrypted_api_key, base_url, model, is_active, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,
                provider_type=excluded.provider_type,
                encrypted_api_key=excluded.encrypted_api_key,
                base_url=excluded.base_url,
                model=excluded.model,
                is_active=excluded.is_active,
                updated_at=excluded.updated_at
            """, (provider_id, name, provider_type, enc_key, base_url, model, 1 if is_active else 0, now))

    def get_provider(self, provider_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM ai_providers WHERE id = ?", (provider_id,)).fetchone()
            if not row:
                return None
            return {
                "id": row["id"],
                "name": row["name"],
                "provider_type": row["provider_type"],
                "api_key": vault.decrypt_secret(row["encrypted_api_key"] or ""),
                "base_url": row["base_url"],
                "model": row["model"],
                "is_active": bool(row["is_active"]),
            }

    def get_all_providers(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM ai_providers ORDER BY name ASC").fetchall()
            return [{
                "id": row["id"],
                "name": row["name"],
                "provider_type": row["provider_type"],
                "api_key": vault.decrypt_secret(row["encrypted_api_key"] or ""),
                "base_url": row["base_url"],
                "model": row["model"],
                "is_active": bool(row["is_active"]),
            } for row in rows]

    def get_active_provider(self) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM ai_providers WHERE is_active = 1 LIMIT 1").fetchone()
            if row:
                return {
                    "id": row["id"],
                    "name": row["name"],
                    "provider_type": row["provider_type"],
                    "api_key": vault.decrypt_secret(row["encrypted_api_key"] or ""),
                    "base_url": row["base_url"],
                    "model": row["model"],
                    "is_active": True,
                }
            return self.get_provider("gemini")

    def set_active_provider(self, provider_id: str):
        with self.get_connection() as conn:
            conn.execute("UPDATE ai_providers SET is_active = 0")
            conn.execute("UPDATE ai_providers SET is_active = 1 WHERE id = ?", (provider_id,))

    # --- Settings Operations ---
    def get_setting(self, key: str, default: str = "") -> str:
        with self.get_connection() as conn:
            row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str):
        with self.get_connection() as conn:
            conn.execute("""
            INSERT INTO settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
            """, (key, str(value)))


db = DatabaseManager()
