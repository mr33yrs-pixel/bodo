import sqlite3
import json
from pathlib import Path
from typing import Dict, Any, List

class MemoryManager:
    def __init__(self, db_path: str = "openclaw_memory.db"):
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._initialize_db()

    def _initialize_db(self):
        # Create tables for diff types of memory
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS long_term_memory (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS short_term_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                role TEXT,
                content TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS working_memory (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        
        # Seed initial Long Term Memory if empty
        self.cursor.execute("SELECT COUNT(*) FROM long_term_memory")
        if self.cursor.fetchone()[0] == 0:
            default_profile = {
                "User Profile": "Senior Hospital Pharmacist (>7 years experience).",
                "Interests": ["Indonesian Stock Market (IDX)", "Polymarket", "Medical RAG"],
                "Job Preferences": [
                    "Senior Hospital Pharmacy/Medical Advisor roles.",
                    "Remote Freelance jobs (verified legit, entry level).",
                    "Medical Content/Consultancy."
                ],
                "Polymarket Strategy": {
                    "Auto-bet": "$1 USD if confidence > 80%.",
                    "TOTAL BANKROLL": "$5 USD.",
                    "KILL-SWITCH": "Active. If $0 is reached, stop the agent until manual top-up.",
                    "NO RE-INJECTION": "If the $5 is lost, stop betting entirely."
                }
            }
            self.update_long_term("profile", default_profile)

    def update_long_term(self, key: str, value: Any):
        val_str = json.dumps(value)
        self.cursor.execute('''
            INSERT INTO long_term_memory (key, value, updated_at) 
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP
        ''', (key, val_str))
        self.conn.commit()
        
    def get_long_term(self, key: str) -> Any:
        self.cursor.execute("SELECT value FROM long_term_memory WHERE key=?", (key,))
        row = self.cursor.fetchone()
        return json.loads(row[0]) if row else None

    def get_all_long_term(self) -> Dict[str, Any]:
        self.cursor.execute("SELECT key, value FROM long_term_memory")
        return {row[0]: json.loads(row[1]) for row in self.cursor.fetchall()}

    def append_short_term(self, session_id: str, role: str, content: str):
        self.cursor.execute('''
            INSERT INTO short_term_memory (session_id, role, content) 
            VALUES (?, ?, ?)
        ''', (session_id, role, content))
        self.conn.commit()

    def get_short_term_history(self, session_id: str, limit: int = 5) -> List[Dict[str, str]]:
        self.cursor.execute('''
            SELECT role, content FROM short_term_memory 
            WHERE session_id=? 
            ORDER BY timestamp DESC LIMIT ?
        ''', (session_id, limit))
        rows = self.cursor.fetchall()
        # Return in chronological order
        return [{"role": row[0], "content": row[1]} for row in reversed(rows)]

    def update_working_memory(self, key: str, value: Any):
        val_str = json.dumps(value)
        self.cursor.execute('''
            INSERT INTO working_memory (key, value, updated_at) 
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP
        ''', (key, val_str))
        self.conn.commit()

    def get_working_memory(self) -> Dict[str, Any]:
        self.cursor.execute("SELECT key, value FROM working_memory")
        return {row[0]: json.loads(row[1]) for row in self.cursor.fetchall()}

    def get_context_string(self) -> str:
        """Returns a string representation of the current state for the LLM."""
        lt_mem = self.get_all_long_term()
        wk_mem = self.get_working_memory()
        
        context = "# LONG-TERM MEMORY (Profile)\n"
        context += json.dumps(lt_mem, indent=2) + "\n\n"
        
        context += "# WORKING MEMORY (System State)\n"
        context += json.dumps(wk_mem, indent=2) + "\n"
        
        return context

    def close(self):
        self.conn.close()
