#!/usr/bin/env python3
import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

# Change to backend directory if it exists
if os.path.exists('backend'):
    os.chdir('backend')
    print("📁 Changed to backend directory")
elif os.path.exists('../backend'):
    os.chdir('../backend')
    print("📁 Changed to backend directory")

print("🚀 Starting RAG System...")
print("🌐 Will be available at: http://localhost:5001")
print("⏹️  Press Ctrl+C to stop")
print("=" * 50)

# Import and run the Flask app
try:
    from app import app
    app.run(debug=True, host='0.0.0.0', port=5001)
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("💡 Make sure you're in the correct directory")
except Exception as e:
    print(f"❌ Error starting app: {e}")
