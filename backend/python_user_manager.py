import json
import hashlib
import secrets
import os
from datetime import datetime
from typing import Dict, List, Optional

class PythonUserManager:
    def __init__(self, data_dir='data'):
        """Initialize Python-based user manager"""
        self.data_dir = data_dir
        self.users_file = os.path.join(data_dir, 'users.json')
        self.ensure_data_directory()
        self.load_users()
    
    def ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        os.makedirs(self.data_dir, exist_ok=True)
    
    def load_users(self):
        """Load users from JSON file"""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    self.users = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.users = {}
        else:
            self.users = {}
    
    def save_users(self):
        """Save users to JSON file"""
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, indent=2, ensure_ascii=False)
    
    def _hash_password(self, password: str) -> str:
        """Hash a password using SHA-256"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    def register_user(self, username: str, password: str, email: Optional[str] = None) -> str:
        """Register a new user"""
        if not username or not password:
            raise ValueError("Username and password are required")
        
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")
        
        if username in self.users:
            raise ValueError("Username already exists")
        
        user_id = secrets.token_urlsafe(16)
        password_hash = self._hash_password(password)
        created_date = datetime.now().isoformat()
        
        self.users[username] = {
            'id': user_id,
            'username': username,
            'password_hash': password_hash,
            'email': email,
            'created_date': created_date,
            'last_login': None
        }
        
        self.save_users()
        return user_id
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate a user and return user info if successful"""
        password_hash = self._hash_password(password)
        
        if username not in self.users:
            return None
        
        user = self.users[username]
        if user['password_hash'] != password_hash:
            return None
        
        # Update last login time
        user['last_login'] = datetime.now().isoformat()
        self.save_users()
        
        return {
            'id': user['id'],
            'username': user['username'],
            'email': user['email']
        }
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user information by user_id"""
        for user in self.users.values():
            if user['id'] == user_id:
                return {
                    'id': user['id'],
                    'username': user['username'],
                    'email': user['email'],
                    'created_date': user['created_date'],
                    'last_login': user['last_login']
                }
        return None
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user information by username"""
        if username in self.users:
            user = self.users[username]
            return {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'created_date': user['created_date'],
                'last_login': user['last_login']
            }
        return None
    
    def delete_user(self, user_id: str) -> bool:
        """Delete a user account"""
        for username, user in list(self.users.items()):
            if user['id'] == user_id:
                del self.users[username]
                self.save_users()
                return True
        return False
    
    def get_all_users(self) -> List[Dict]:
        """Get all users (for admin purposes)"""
        return [
            {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'created_date': user['created_date'],
                'last_login': user['last_login']
            }
            for user in self.users.values()
        ]
    
    def update_user_email(self, user_id: str, new_email: str) -> bool:
        """Update user's email address"""
        for user in self.users.values():
            if user['id'] == user_id:
                user['email'] = new_email
                self.save_users()
                return True
        return False
    
    def get_user_stats(self) -> Dict:
        """Get user statistics"""
        total_users = len(self.users)
        active_users = sum(1 for user in self.users.values() if user['last_login'])
        
        return {
            'total_users': total_users,
            'active_users': active_users,
            'inactive_users': total_users - active_users
        }
