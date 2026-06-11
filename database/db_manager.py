import os
import sqlite3
from pathlib import Path
from utils.logger import logger

class DatabaseManager:
    """
    Manages transaction processing pools for SQLite persistence, supporting 
    multi-user sandboxing, tracking analysis metrics, and session audit trails.
    """
    def __init__(self):
        # Resolve path boundaries strictly relative to the project execution root
        self.db_path = Path(__file__).resolve().parent.parent / "database" / "resume_ai.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_production_schema()

    def _get_connection(self) -> sqlite3.Connection:
        """Returns a thread-safe connection instance with dictionary parsing rows enabled."""
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        # Enforce foreign key constraints inside the engine layer natively
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _initialize_production_schema(self):
        """Builds relational database schema boundaries if missing from the disk architecture."""
        queries = [
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS resume_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                extracted_text TEXT NOT NULL,
                ats_score INTEGER DEFAULT 0,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS reports_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                resume_id INTEGER NOT NULL,
                jd_text TEXT,
                match_score INTEGER DEFAULT 0,
                missing_skills TEXT,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (resume_id) REFERENCES resume_history(id) ON DELETE CASCADE
            );
            """
        ]
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                for query in queries:
                    cursor.execute(query)
                conn.commit()
            logger.info("Production database engine schemas synchronized perfectly.")
        except Exception as fault:
            logger.error(f"Critical relational infrastructure schema build failure: {str(fault)}")
            raise fault

    # --- USER AUTHENTICATION QUERIES ---
    def create_user(self, username: str, password_hash: str) -> bool:
        """Registers a sandboxed profile path inside the identity ledger matrices."""
        query = "INSERT INTO users (username, password_hash) VALUES (?, ?);"
        try:
            with self._get_connection() as conn:
                conn.execute(query, (username.strip().lower(), password_hash))
                conn.commit()
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"Registration checkpoint bypass attempt: user '{username}' already exists.")
            return False
        except Exception as e:
            logger.error(f"Failed to commit user authorization matrix: {str(e)}")
            return False

    def get_user_by_username(self, username: str):
        """Retrieves an identity record row matching the username query parameter."""
        query = "SELECT * FROM users WHERE username = ?;"
        try:
            with self._get_connection() as conn:
                row = conn.execute(query, (username.strip().lower(),)).fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Identity row retrieval anomaly encountered: {str(e)}")
            return None

    # --- COMPREHENSIVE HISTORY RETRIEVAL QUERIES ---
    def log_resume_ingestion(self, user_id: int, filename: str, text: str, ats_score: int) -> int:
        """Stores extracted text and calculated index performance data inside the tracking pool."""
        query = """
            INSERT INTO resume_history (user_id, filename, extracted_text, ats_score) 
            VALUES (?, ?, ?, ?);
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(query, (user_id, filename, text, ats_score))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Failed to log ingested profile tracking indices: {str(e)}")
            return -1

    def get_user_resume_history(self, user_id: int) -> list:
        """Pulls all past parsed document elements mapped directly to the active profile ID."""
        query = "SELECT id, filename, ats_score, uploaded_at FROM resume_history WHERE user_id = ? ORDER BY uploaded_at DESC;"
        try:
            with self._get_connection() as conn:
                rows = conn.execute(query, (user_id,)).fetchall()
                return [dict(r) for r in rows]
        except Exception as e:
            logger.error(f"Could not construct historical analysis matrices: {str(e)}")
            return []