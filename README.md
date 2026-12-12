# RAG Document Query System

A full-stack application that allows users to upload documents and query them using Retrieval-Augmented Generation (RAG) with OpenAI's API.

> **About this project**
> I built this as my own version of a document Q&A system, based on what I learned during my co-op at Saudi Aramco.
> The code here is my own. It contains no Saudi Aramco code, documents or data.

![RAG Document System interface](docs/screenshot.png)

## Features

- **Document Management**: Upload, view, and delete documents (TXT, PDF, DOCX)
- **Vector Search**: Automatic document chunking and vector embedding using ChromaDB
- **AI-Powered Queries**: Ask questions about your documents using OpenAI's GPT models
- **Modern UI**: Beautiful, responsive web interface with drag-and-drop file upload
- **Real-time Processing**: Instant document processing and query responses
- **Multi-user accounts**: Register and log in; each user's documents are kept separate
- **Article-aware chunking**: Detects Article/Section/Chapter headings (including Arabic "المادة") and tags each chunk with article metadata; see [CHUNKING_SYSTEM.md](docs/CHUNKING_SYSTEM.md)
- **Arabic and English support**

## Technology Stack

### Backend
- **Flask**: Python web framework
- **ChromaDB**: Vector database for document embeddings
- **OpenAI API**: GPT models for generating answers
- **SQLite**: Document metadata storage
- **Sentence Transformers**: Text embedding generation

### Frontend
- **HTML5/CSS3/JavaScript**: Modern web interface
- **Bootstrap 5**: Responsive UI framework
- **Font Awesome**: Icons
- **Drag & Drop API**: File upload interface

## Project Structure

```
RAG-Document-Query/
├── backend/
│   ├── app.py                     # Flask app and API routes
│   ├── vector_store.py            # Chunking, embeddings and ChromaDB search
│   ├── document_manager.py        # Document storage
│   ├── python_document_manager.py # File-based document metadata
│   ├── python_user_manager.py     # User accounts
│   ├── templates/index.html       # Web interface
│   └── static/                    # CSS and JavaScript
├── scripts/segment_pdf.py         # Split a PDF into article-based chunks
├── tests/                         # Installation, chunking and end-to-end tests
├── docs/                          # Installation guide, chunking design, screenshot
├── requirements.txt
├── env.example                    # Copy to .env and add your OpenAI key
├── setup.py                       # Creates the venv and installs dependencies
└── run.py                         # Starts the app
```

## Quick Start

### 1. Setup Environment

Run the setup script to create the virtual environment and install dependencies:

```bash
python setup.py
```

### 2. Configure API Keys

Copy the environment template and add your OpenAI API key:

```bash
cp env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_actual_openai_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
```

### 3. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. Run the Application

```bash
cd backend
python app.py
```

The application will start on `http://localhost:5001`

## Usage

### Uploading Documents

1. Open the web interface in your browser
2. Drag and drop files or click to browse
3. Supported formats: TXT, PDF, DOCX (max 16MB)
4. Click "Upload" to process the document

### Querying Documents

1. Enter your question in the query box
2. Click "Ask Question" or press Enter
3. The system will search through your documents and provide an AI-generated answer
4. View the sources that were used to generate the answer

### Managing Documents

- View all uploaded documents in the sidebar
- Delete documents you no longer need
- See document previews and upload dates

## API Endpoints

- `GET /api/documents` - Get all documents
- `POST /api/documents` - Upload a new document
- `DELETE /api/documents/<id>` - Delete a document
- `POST /api/query` - Query documents with a question

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `FLASK_ENV`: Flask environment (development/production)
- `FLASK_DEBUG`: Enable/disable Flask debug mode

### File Upload Settings

- Maximum file size: 16MB
- Supported formats: TXT, PDF, DOCX
- Upload directory: `uploads/`

### Vector Database Settings

- Database: ChromaDB (persistent storage)
- Embedding model: `all-MiniLM-L6-v2`
- Chunk size: 1000 characters with 200 character overlap

## Development

### Adding New Features

1. **Backend**: Modify files in the `backend/` directory
2. **Frontend**: Update HTML, CSS, or JavaScript files
3. **Dependencies**: Add new packages to `requirements.txt`

### Testing

```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run the application
cd backend
python app.py

# Test API endpoints
curl http://localhost:5001/api/documents
```

## Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure your API key is correctly set in the `.env` file
   - Verify you have sufficient API credits

2. **File Upload Issues**
   - Check file size (max 16MB)
   - Ensure file format is supported (TXT, PDF, DOCX)

3. **ChromaDB Issues**
   - Delete the `chroma_db/` folder to reset the vector database
   - Ensure you have write permissions in the project directory

4. **Port Already in Use**
   - Change the port in `app.py` (line with `app.run()`)
   - Or kill the process using port 5001

### Logs

Check the console output for detailed error messages. The application runs in debug mode by default.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the console logs
3. Ensure all dependencies are installed
4. Verify your OpenAI API key is valid
