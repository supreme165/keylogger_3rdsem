"""
Database module for Keylogger Tool
"""

import sqlite3
import datetime

class Database:
    def __init__(self, db_name="keylogger.db"):
        self.db_name = db_name
        self.conn = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_name)
    
    def create_tables(self):
        """Create necessary tables"""
        cursor = self.conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                keystroke TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def create_user(self, username, hashed_password):
        """Create new user"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_user(self, username):
        """Get user by username"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        return cursor.fetchone()
    
    def save_log(self, username, keystroke):
        """Save keystroke to database"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO logs (username, keystroke, timestamp) VALUES (?, ?, ?)",
            (username, keystroke, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        self.conn.commit()
    
    def get_logs(self, username=None, limit=100):
        """Get logs for user"""
        cursor = self.conn.cursor()
        
        if username:
            cursor.execute(
                "SELECT * FROM logs WHERE username = ? ORDER BY timestamp DESC LIMIT ?",
                (username, limit)
            )
        else:
            cursor.execute(
                "SELECT * FROM logs ORDER BY timestamp DESC LIMIT ?",
                (limit,)
            )
        
        return cursor.fetchall()
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()