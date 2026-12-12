#!/usr/bin/env python3
"""
Test script to verify RAG system installation
Run this script to check if all dependencies are properly installed
"""

import sys
import os
from pathlib import Path

def test_python_version():
    """Test Python version"""
    print("Testing Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} - Requires Python 3.8+")
        return False

def test_imports():
    """Test if all required packages can be imported"""
    print("\nTesting package imports...")
    
    packages = [
        ('flask', 'Flask'),
        ('flask_cors', 'CORS'),
        ('chromadb', 'ChromaDB'),
        ('openai', 'OpenAI'),
        ('dotenv', 'load_dotenv'),
        ('PyPDF2', 'PyPDF2'),
        ('docx', 'Document'),
        ('sentence_transformers', 'SentenceTransformer'),
        ('numpy', 'numpy'),
        ('pandas', 'pandas')
    ]
    
    failed_imports = []
    
    for package, display_name in packages:
        try:
            __import__(package)
            print(f"✓ {display_name} - OK")
        except ImportError as e:
            print(f"✗ {display_name} - FAILED: {e}")
            failed_imports.append(display_name)
    
    return len(failed_imports) == 0, failed_imports

def test_file_structure():
    """Test if all required files and directories exist"""
    print("\nTesting file structure...")
    
    required_files = [
        'backend/app.py',
        'backend/document_manager.py',
        'backend/vector_store.py',
        'backend/templates/index.html',
        'backend/static/css/style.css',
        'backend/static/js/app.js',
        'requirements.txt',
        '.env'
    ]
    
    required_dirs = [
        'uploads',
        'chroma_db',
        'backend/templates',
        'backend/static/css',
        'backend/static/js'
    ]
    
    missing_files = []
    missing_dirs = []
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✓ {file_path} - OK")
        else:
            print(f"✗ {file_path} - MISSING")
            missing_files.append(file_path)
    
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✓ {dir_path}/ - OK")
        else:
            print(f"✗ {dir_path}/ - MISSING")
            missing_dirs.append(dir_path)
    
    return len(missing_files) == 0 and len(missing_dirs) == 0, missing_files, missing_dirs

def test_env_file():
    """Test if .env file has been configured"""
    print("\nTesting environment configuration...")
    
    env_file = Path('.env')
    if not env_file.exists():
        print("✗ .env file - MISSING")
        return False
    
    env_content = env_file.read_text()
    if 'your_openai_api_key_here' in env_content:
        print("⚠ .env file - NEEDS API KEY")
        print("  Please update the .env file with your OpenAI API key")
        return False
    else:
        print("✓ .env file - CONFIGURED")
        return True

def test_openai_connection():
    """Test OpenAI API connection"""
    print("\nTesting OpenAI API connection...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("✗ OpenAI API Key - NOT SET")
            return False
        
        # Try to import OpenAI and test basic functionality
        import openai
        openai.api_key = api_key
        
        # This is a simple test - we won't actually make a request
        print("✓ OpenAI API Key - SET")
        print("  (Note: Actual API calls will be tested when you run the application)")
        return True
        
    except Exception as e:
        print(f"✗ OpenAI API - ERROR: {e}")
        return False

def main():
    """Run all tests"""
    print("RAG System Installation Test")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Test Python version
    if not test_python_version():
        all_tests_passed = False
    
    # Test package imports
    imports_ok, failed_imports = test_imports()
    if not imports_ok:
        all_tests_passed = False
        print(f"\nFailed imports: {', '.join(failed_imports)}")
        print("Run: pip install -r requirements.txt")
    
    # Test file structure
    structure_ok, missing_files, missing_dirs = test_file_structure()
    if not structure_ok:
        all_tests_passed = False
        print(f"\nMissing files: {', '.join(missing_files)}")
        print(f"Missing directories: {', '.join(missing_dirs)}")
    
    # Test environment configuration
    env_ok = test_env_file()
    
    # Test OpenAI connection
    openai_ok = test_openai_connection()
    
    print("\n" + "=" * 50)
    if all_tests_passed and env_ok and openai_ok:
        print("🎉 All tests passed! Your RAG system is ready to use.")
        print("\nNext steps:")
        print("1. Run: python run.py")
        print("2. Open: http://localhost:5000")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        
        if not imports_ok:
            print("\nTo fix import issues:")
            print("1. Activate virtual environment")
            print("2. Run: pip install -r requirements.txt")
        
        if not env_ok:
            print("\nTo fix environment issues:")
            print("1. Edit .env file")
            print("2. Add your OpenAI API key")

if __name__ == "__main__":
    main()
