#!/usr/bin/env python3
"""
Setup script for RAG Document Query System
This script sets up the virtual environment and installs dependencies
"""

import os
import sys
import subprocess
import venv
from pathlib import Path

def create_virtual_environment():
    """Create a virtual environment for the project"""
    venv_path = Path("venv")
    
    if venv_path.exists():
        print("Virtual environment already exists.")
        return str(venv_path)
    
    print("Creating virtual environment...")
    venv.create(venv_path, with_pip=True)
    print(f"Virtual environment created at: {venv_path}")
    return str(venv_path)

def install_dependencies(venv_path):
    """Install project dependencies"""
    print("Installing dependencies...")
    
    # Determine the correct pip path based on OS
    if os.name == 'nt':  # Windows
        pip_path = os.path.join(venv_path, "Scripts", "pip.exe")
        python_path = os.path.join(venv_path, "Scripts", "python.exe")
    else:  # Unix-like systems
        pip_path = os.path.join(venv_path, "bin", "pip")
        python_path = os.path.join(venv_path, "bin", "python")
    
    try:
        # Upgrade pip first
        subprocess.run([python_path, "-m", "pip", "install", "--upgrade", "pip"], check=True)
        
        # Install requirements
        subprocess.run([pip_path, "install", "-r", "requirements.txt"], check=True)
        print("Dependencies installed successfully!")
        
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    directories = [
        "uploads",
        "chroma_db",
        "backend/static/css",
        "backend/static/js",
        "backend/templates"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if not env_file.exists() and env_example.exists():
        env_file.write_text(env_example.read_text())
        print("Created .env file from template. Please update with your API keys.")
    elif not env_file.exists():
        env_content = """OPENAI_API_KEY=your_openai_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True"""
        env_file.write_text(env_content)
        print("Created .env file. Please update with your API keys.")

def main():
    """Main setup function"""
    print("Setting up RAG Document Query System...")
    print("=" * 50)
    
    # Create directories
    create_directories()
    
    # Create virtual environment
    venv_path = create_virtual_environment()
    
    # Install dependencies
    install_dependencies(venv_path)
    
    # Create .env file
    create_env_file()
    
    print("=" * 50)
    print("Setup completed successfully!")
    print("\nNext steps:")
    print("1. Update the .env file with your OpenAI API key")
    print("2. Activate the virtual environment:")
    if os.name == 'nt':  # Windows
        print("   venv\\Scripts\\activate")
    else:  # Unix-like systems
        print("   source venv/bin/activate")
    print("3. Run the application:")
    print("   cd backend && python app.py")
    print("\nThen open your browser to http://localhost:5000")

if __name__ == "__main__":
    main()
