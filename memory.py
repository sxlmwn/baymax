import sqlite3
import json
from typing import List, Dict, Optional
from datetime import datetime
import os

class ConversationMemory:
    def __init__(self, db_path: str = "baymax_memory.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Conversations table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                title TEXT DEFAULT 'Untitled Chat'
            )
            """)
            
            # Messages table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER,
                role TEXT,
                content TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id)
            )
            """)
            
            # User profiles table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                name TEXT,
                medical_info TEXT,
                preferences TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            
            conn.commit()
    
    def create_conversation(self, user_id: str, title: str = None) -> int:
        """Create new conversation and return ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO conversations (user_id, title) VALUES (?, ?)",
                (user_id, title or "Untitled Chat")
            )
            conn.commit()
            return cursor.lastrowid
    
    def add_message(self, conversation_id: int, role: str, content: str):
        """Add message to conversation"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
                (conversation_id, role, content)
            )
            conn.commit()
    
    def get_conversation_history(self, conversation_id: int, limit: int = 20) -> List[Dict]:
        """Get recent messages from conversation"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY timestamp DESC LIMIT ? ",
                (conversation_id, limit)
            )
            messages = cursor.fetchall()
            # Reverse to get chronological order
            return [{"role": msg[0], "content": msg[1]} for msg in reversed(messages)]
    
    def update_user_profile(self, user_id: str, name: str = None, medical_info: Dict = None, preferences: Dict = None):
        """Store or update user profile"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            medical_json = json.dumps(medical_info) if medical_info else None
            prefs_json = json.dumps(preferences) if preferences else None
            
            cursor.execute(
                "SELECT user_id FROM user_profiles WHERE user_id = ?",
                (user_id,)
            )
            exists = cursor.fetchone()
            
            if exists:
                cursor.execute(
                    "UPDATE user_profiles SET name = ?, medical_info = ?, preferences = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                    (name, medical_json, prefs_json, user_id)
                )
            else:
                cursor.execute(
                    "INSERT INTO user_profiles (user_id, name, medical_info, preferences) VALUES (?, ?, ?, ?)",
                    (user_id, name, medical_json, prefs_json)
                )
            
            conn.commit()
    
    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """Get user profile"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name, medical_info, preferences FROM user_profiles WHERE user_id = ?",
                (user_id,)
            )
            result = cursor.fetchone()
            
            if result:
                return {
                    "name": result[0],
                    "medical_info": json.loads(result[1]) if result[1] else {},
                    "preferences": json.loads(result[2]) if result[2] else {}
                }
            return None
    
    def clear_old_messages(self, conversation_id: int, keep_count: int = 50):
        """Keep only recent messages to manage database size"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """DELETE FROM messages WHERE id NOT IN 
                (SELECT id FROM messages WHERE conversation_id = ? 
                ORDER BY timestamp DESC LIMIT ?)""",
                (conversation_id, keep_count)
            )
            conn.commit()
