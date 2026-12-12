#!/usr/bin/env python3
"""
RAG System Startup Script
Handles path issues and starts the Flask application
"""

import os
import sys
import subprocess
from pathlib import Path

def find_rag_project():
    """Find the RAG project directory"""
    possible_paths = [
        ".",
        "backend",
        "../backend", 
        "OneDrive/سطح المكتب/RAG",
        "OneDrive/Desktop/RAG"
    ]
    
    for path in possible_paths:
        if os.path.exists(os.path.join(path, "backend", "app.py")):
            return os.path.join(path, "backend")
    
    return None

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_content = """OPENAI_API_KEY=your_openai_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_here_change_this_in_production
"""
    
    env_files = [".env", "backend/.env"]
    for env_file in env_files:
        if not os.path.exists(env_file):
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(env_content)
            print(f"✅ Created {env_file}")
            print("⚠️  Please update OPENAI_API_KEY in .env file!")

def start_application():
    """Start the RAG application"""
    print("🚀 Starting RAG Document Query System...")
    print("=" * 50)
    
    # Find project directory
    backend_dir = find_rag_project()
    if not backend_dir:
        print("❌ RAG project directory not found!")
        print("Please ensure you're in the correct directory.")
        return False
    
    print(f"📁 Found project at: {os.path.abspath(backend_dir)}")
    
    # Create .env file
    create_env_file()
    
    # Change to backend directory
    os.chdir(backend_dir)
    
    # Start Flask application
    try:
        print("🔥 Starting Flask application...")
        print("🌐 Open your browser to: http://localhost:5001")
        print("📋 Features available:")
        print("   • User registration and login")
        print("   • Document upload (PDF, DOCX, TXT)")
        print("   • RAG query system")
        print("   • Multi-user document isolation")
        print("\n⏹️  Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Start the app
        subprocess.run([sys.executable, "app.py"])
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped.")
        return True
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        return False

if __name__ == "__main__":
    success = start_application()
    if not success:
        sys.exit(1)
