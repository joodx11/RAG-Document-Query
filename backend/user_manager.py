import sqlite3
import hashlib
import secrets
from datetime import datetime

class UserManager:
    def __init__(self, db_path='documents.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the SQLite database for user accounts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                created_date TEXT,
                last_login TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _hash_password(self, password):
        """Hash a password using SHA-256"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    def register_user(self, username, password, email=None):
        """Register a new user"""
        if not username or not password:
            raise ValueError("Username and password are required")
        
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")
        
        user_id = secrets.token_urlsafe(16)
        password_hash = self._hash_password(password)
        created_date = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (id, username, password_hash, email, created_date, last_login)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, username, password_hash, email, created_date, None))
            
            conn.commit()
            return user_id
        except sqlite3.IntegrityError:
            raise ValueError("Username already exists")
        finally:
            conn.close()
    
    def authenticate_user(self, username, password):
        """Authenticate a user and return user_id if successful"""
        password_hash = self._hash_password(password)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email FROM users 
            WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        row = cursor.fetchone()
        
        if row:
            user_id = row[0]
            # Update last login time
            cursor.execute('''
                UPDATE users SET last_login = ? WHERE id = ?
            ''', (datetime.now().isoformat(), user_id))
            conn.commit()
            
            user_info = {
                'id': row[0],
                'username': row[1],
                'email': row[2]
            }
            conn.close()
            return user_info
        
        conn.close()
        return None
    
    def get_user_by_id(self, user_id):
        """Get user information by user_id"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, created_date, last_login 
            FROM users WHERE id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'username': row[1],
                'email': row[2],
                'created_date': row[3],
                'last_login': row[4]
            }
        return None
    
    def delete_user(self, user_id):
        """Delete a user account"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
        
        conn.commit()
        conn.close()

