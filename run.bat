@echo off
echo Starting RAG Document Query System...
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Virtual environment not found!
    echo Please run 'python setup.py' first to set up the project.
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist ".env" (
    echo Environment file (.env) not found!
    echo Please copy env.example to .env and add your OpenAI API key.
    pause
    exit /b 1
)

REM Activate virtual environment and run application
echo Activating virtual environment and starting Flask application...
echo Open your browser to: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

call venv\Scripts\activate.bat
cd backend
python app.py

pause
