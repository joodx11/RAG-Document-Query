#!/usr/bin/env python3
"""
Run script for RAG Document Query System
This script activates the virtual environment and starts the Flask application
"""

import os
import sys
import subprocess   
from pathlib import Path

def check_virtual_environment():
    """Check if virtual environment exists"""
    venv_path = Path("venv")
    if not venv_path.exists():
        print("Virtual environment not found!")
        print("Please run 'python setup.py' first to set up the project.")
        return False
    return True

def check_env_file():
    """Check if .env file exists and has API key"""
    env_file = Path(".env")
    if not env_file.exists():
        print("Environment file (.env) not found!")
        print("Creating .env file from template...")
        # Create .env file from template
        env_example = Path("env.example")
        if env_example.exists():
            env_content = env_example.read_text()
            env_file.write_text(env_content)
            print("Created .env file. You can update the OpenAI API key later.")
        else:
            print("Please create a .env file manually.")
            return False
    
    # Check if API key is set (but don't fail if it's not)
    env_content = env_file.read_text()
    if "your_openai_api_key_here" in env_content:
        print("Note: OpenAI API key is not configured. The app will work with fallback responses.")
        print("To get AI-powered answers, update OPENAI_API_KEY in the .env file.")
    
    return True

def run_application():
    """Run the Flask application"""
    print("Starting RAG Document Query System...")
    print("=" * 50)
    
    # Check prerequisites
    if not check_virtual_environment():
        sys.exit(1)
    
    if not check_env_file():
        sys.exit(1)
    
    # Determine the correct python path based on OS
    if os.name == 'nt':  # Windows
        python_path = os.path.join("venv", "Scripts", "python.exe")
    else:  # Unix-like systems
        python_path = os.path.join("venv", "bin", "python")
    
    # Change to backend directory
    backend_path = Path("backend")
    if not backend_path.exists():
        print("Backend directory not found!")
        sys.exit(1)
    
    # Start the Flask application
    try:
        print("Starting Flask application...")
        print("Open your browser to: http://localhost:5000")
        print("Press Ctrl+C to stop the server")
        print("=" * 50)
        
        subprocess.run([
            python_path, 
            "app.py"
        ], cwd="backend")
        
    except KeyboardInterrupt:
        print("\nServer stopped.")
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":    
    run_application()
    