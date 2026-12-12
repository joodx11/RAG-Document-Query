# Installation Guide for RAG Document Query System

## Prerequisites

### 1. Install Python

Before setting up the RAG system, you need to install Python on your system.

#### Windows:
1. Go to [python.org](https://www.python.org/downloads/)
2. Download Python 3.8 or higher
3. **IMPORTANT**: During installation, check "Add Python to PATH"
4. Verify installation by opening Command Prompt and typing: `python --version`

#### macOS:
1. Install using Homebrew: `brew install python`
2. Or download from [python.org](https://www.python.org/downloads/)

#### Linux:
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv

# CentOS/RHEL
sudo yum install python3 python3-pip
```

### 2. Verify Python Installation

Open a terminal/command prompt and run:
```bash
python --version
# or
python3 --version
```

You should see something like: `Python 3.8.x` or higher.

## Setup Instructions

### Step 1: Clone/Download the Project

If you haven't already, make sure all project files are in the `RAG` directory.

### Step 2: Create Virtual Environment

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

With the virtual environment activated, run:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

1. The `.env` file should already be created from the template
2. Edit the `.env` file and replace `your_openai_api_key_here` with your actual OpenAI API key:

```
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
FLASK_ENV=development
FLASK_DEBUG=True
```

### Step 5: Run the Application

**Option 1: Using the run script (Windows)**
```cmd
run.bat
```

**Option 2: Manual activation**
```cmd
# Activate virtual environment
venv\Scripts\activate

# Navigate to backend directory
cd backend

# Run the application
python app.py
```

**Option 3: Using the Python run script**
```cmd
python run.py
```

### Step 6: Access the Application

Open your web browser and go to: `http://localhost:5000`

## Troubleshooting

### Python Not Found Error

If you get "Python was not found" error:

1. **Windows**: Make sure Python was added to PATH during installation
2. Try using `py` instead of `python`: `py -m venv venv`
3. Try using full path to Python executable

### Permission Errors (macOS/Linux)

If you get permission errors:
```bash
sudo pip install -r requirements.txt
```

### Port Already in Use

If port 5000 is already in use:
1. Edit `backend/app.py`
2. Change the port in the last line: `app.run(debug=True, host='0.0.0.0', port=5001)`

### OpenAI API Key Issues

1. Make sure your API key is valid and has credits
2. Check that the key is correctly set in the `.env` file
3. Ensure there are no extra spaces or quotes around the key

### Virtual Environment Issues

If the virtual environment doesn't work:
```bash
# Delete and recreate
rmdir /s venv  # Windows
rm -rf venv    # macOS/Linux

# Create new virtual environment
python -m venv venv
```

## File Structure After Setup

```
RAG/
├── backend/
│   ├── app.py
│   ├── document_manager.py
│   ├── vector_store.py
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── app.js
├── uploads/              # Created automatically
├── chroma_db/           # Created automatically
├── venv/                # Virtual environment
├── requirements.txt
├── .env                 # Your environment variables
├── setup.py
├── run.py
├── run.bat             # Windows batch file
└── README.md
```

## Next Steps

1. Upload some test documents (TXT, PDF, or DOCX files)
2. Ask questions about your documents
3. Explore the document management features

## Getting Help

If you encounter issues:
1. Check the console output for error messages
2. Verify all prerequisites are installed
3. Make sure your OpenAI API key is valid
4. Check that all files are in the correct locations
