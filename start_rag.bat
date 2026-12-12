@echo off
echo Starting RAG Document Query System...
echo.
cd /d "%~dp0"
echo Current directory: %CD%
echo.
echo Starting Flask application...
echo Open your browser to: http://localhost:5001
echo Press Ctrl+C to stop the server
echo.
venv\Scripts\python.exe backend\app.py
pause
