"""
Authentication module for Keylogger Tool
"""

import hashlib
import sqlite3

class Auth:
    def __init__(self, database):
        self.db = database
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register(self, username, password):
        """Register new user"""
        if not username or not password:
            return False, "Username and password required"
        
        # Check if username exists
        if self.db.get_user(username):
            return False, "Username already exists"
        
        # Hash password and save
        hashed = self.hash_password(password)
        if self.db.create_user(username, hashed):
            return True, "Registration successful"
        
        return False, "Registration failed"
    
    def login(self, username, password):
        """Login user"""
        if not username or not password:
            return False, "Username and password required"
        
        # Get user from database
        user = self.db.get_user(username)
        if not user:
            return False, "User not found"
        
        # Verify password
        hashed = self.hash_password(password)
        if user[2] == hashed:
            return True, user
        
        return False, "Invalid password"