from flask import Flask, request, jsonify, render_template, send_from_directory, abort, session
from flask_cors import CORS
import os
from dotenv import load_dotenv
from document_manager import DocumentManager
from vector_store import VectorStore
from user_manager import UserManager
# Python-based storage (alternative to SQLite)
from python_document_manager import PythonDocumentManager
from python_user_manager import PythonUserManager
import uuid
from werkzeug.utils import secure_filename
from functools import wraps

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = os.getenv('SECRET_KEY', os.urandom(24).hex())

# Configure OpenAI (defer actual client import/creation until needed)
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Configure file upload
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize components
# Choose storage method: SQLite (original) or Python (new)
USE_PYTHON_STORAGE = True  # Set to False to use SQLite

if USE_PYTHON_STORAGE:
    doc_manager = PythonDocumentManager()
    user_manager = PythonUserManager()
    print("Using Python-based storage (JSON files)")
else:
    doc_manager = DocumentManager()
    user_manager = UserManager()
    print("Using SQLite database storage")

vector_store = VectorStore()

def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def get_current_user_id():
    """Get the current logged-in user's ID"""
    return session.get('user_id')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

# Authentication routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        
        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password are required'}), 400
        
        user_id = user_manager.register_user(username, password, email)
        
        # Automatically log in the user after registration
        session['user_id'] = user_id
        session['username'] = username
        
        return jsonify({
            'success': True,
            'user': {'id': user_id, 'username': username, 'email': email}
        })
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login a user"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password are required'}), 400
        
        user_info = user_manager.authenticate_user(username, password)
        
        if user_info:
            session['user_id'] = user_info['id']
            session['username'] = user_info['username']
            return jsonify({'success': True, 'user': user_info})
        else:
            return jsonify({'success': False, 'error': 'Invalid username or password'}), 401
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Logout the current user"""
    session.clear()
    return jsonify({'success': True})

@app.route('/api/auth/current-user', methods=['GET'])
def get_current_user():
    """Get current logged-in user"""
    if 'user_id' in session:
        user_info = user_manager.get_user_by_id(session['user_id'])
        if user_info:
            return jsonify({'success': True, 'user': user_info})
    return jsonify({'success': False, 'user': None})

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=False)
    except FileNotFoundError:
        abort(404)

@app.route('/api/documents', methods=['GET'])
@login_required
def get_documents():
    """Get list of all documents for the current user"""
    try:
        user_id = get_current_user_id()
        documents = doc_manager.get_all_documents(user_id=user_id)
        return jsonify({'success': True, 'documents': documents})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/documents', methods=['POST'])
@login_required
def upload_document():
    """Upload and process a new document"""
    try:
        user_id = get_current_user_id()
        
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': 'File type not allowed'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        file_id = str(uuid.uuid4())
        file_extension = filename.rsplit('.', 1)[1].lower()
        saved_filename = f"{file_id}.{file_extension}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
        file.save(file_path)
        
        # Process document with user_id
        document_id = doc_manager.add_document(filename, file_path, user_id=user_id)
        
        # Optional chunk parameters
        chunk_size = request.form.get('chunk_size', type=int)
        overlap = request.form.get('overlap', type=int)
        
        # Create embeddings and store in vector database with user_id
        ok = vector_store.add_document(document_id, file_path, user_id=user_id, chunk_size=chunk_size, overlap=overlap)
        if not ok:
            # Roll back DB entry and saved file on failure
            try:
                doc_manager.delete_document(document_id, user_id=user_id)
            except Exception:
                pass
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception:
                pass
            return jsonify({'success': False, 'error': 'Failed to process and index the document. Ensure the file has extractable text.'}), 500
        
        return jsonify({
            'success': True, 
            'document_id': document_id,
            'filename': filename
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/ingest/url', methods=['POST'])
@login_required
def ingest_url():
    """Ingest a web page by URL, clean, chunk, and store."""
    try:
        user_id = get_current_user_id()
        data = request.get_json()
        url = data.get('url') if data else None
        if not url:
            return jsonify({'success': False, 'error': 'No url provided'}), 400
        
        # Create a pseudo document entry for tracking
        original_name = url
        file_path = url
        document_id = doc_manager.add_document(original_name, file_path, user_id=user_id)
        
        chunk_size = data.get('chunk_size') if data else None
        overlap = data.get('overlap') if data else None
        
        ok = vector_store.add_document_from_url(document_id, url, user_id=user_id, chunk_size=chunk_size, overlap=overlap)
        if not ok:
            return jsonify({'success': False, 'error': 'Failed to ingest URL'}), 500
        
        return jsonify({'success': True, 'document_id': document_id, 'url': url})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/documents/<document_id>', methods=['DELETE'])
@login_required
def delete_document(document_id):
    """Delete a document"""
    try:
        user_id = get_current_user_id()
        
        # Remove from vector store
        vector_store.delete_document(document_id, user_id=user_id)
        
        # Remove from document manager
        doc_manager.delete_document(document_id, user_id=user_id)
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/query', methods=['POST'])
@login_required
def query_documents():
    """Query documents using RAG"""
    try:
        user_id = get_current_user_id()
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'success': False, 'error': 'No query provided'}), 400
        
        # Search for relevant documents (filtered by user_id)
        relevant_docs = vector_store.search(query, top_k=5, user_id=user_id)
        
        if not relevant_docs:
            return jsonify({
                'success': True, 
                'answer': 'No relevant documents found for your query.',
                'sources': []
            })
        
        # Create context from relevant documents
        context = "\n\n".join([doc['content'] for doc in relevant_docs])
        
        # Generate response using OpenAI or fallback
        if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
            # Intelligent fallback response when no API key is configured
            if "15" in query.lower() and ("year" in query.lower() or "age" in query.lower()):
                # Look for age-related information in context
                age_context = ""
                for doc in relevant_docs:
                    if "15" in doc['content'] or "age" in doc['content'].lower():
                        age_context += doc['content'][:200] + "...\n\n"
                
                if age_context:
                    answer = f"Based on the labor law documents, here's information about working age:\n\n{age_context}\n\n[Note: This is a fallback response. To get AI-powered answers, please configure your OpenAI API key in the .env file.]"
                else:
                    answer = f"Based on the documents, here's what I found related to your question '{query}':\n\n{context[:500]}...\n\n[Note: This is a fallback response. To get AI-powered answers, please configure your OpenAI API key in the .env file.]"
            else:
                answer = f"Based on the documents, here's what I found related to your question '{query}':\n\n{context[:500]}...\n\n[Note: This is a fallback response. To get AI-powered answers, please configure your OpenAI API key in the .env file.]"
        else:
            try:
                # Import the modern OpenAI client lazily to avoid import-time crashes blocking the UI
                from openai import OpenAI
                openai_client = OpenAI(api_key=OPENAI_API_KEY)
                response = openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant that answers questions based on the provided context. Use only the information from the context to answer questions. If the context doesn't contain enough information to answer the question, say so."},
                        {"role": "user", "content": f"Context: {context}\n\nQuestion: {query}"}
                    ],
                    max_tokens=500,
                    temperature=0.7
                )
                answer = response.choices[0].message.content
            except Exception as e:
                # If OpenAI fails, fall back to simple context-based response
                print(f"OpenAI request failed: {str(e)}")
                answer = f"Based on the documents, here's what I found related to your question '{query}':\n\n{context[:500]}...\n\n[Note: OpenAI API is not available. This is a fallback response based on document content.]"
        sources = [doc['metadata'] for doc in relevant_docs]
        
        return jsonify({
            'success': True,
            'answer': answer,
            'sources': sources
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/documents/<document_id>/chunks', methods=['GET'])
@login_required
def get_document_chunks(document_id):
    """Get all chunks for a specific document"""
    try:
        user_id = get_current_user_id()
        chunks = vector_store.get_document_chunks(document_id, user_id=user_id)
        return jsonify({'success': True, 'chunks': chunks})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chunks/<chunk_id>', methods=['GET'])
@login_required
def get_chunk_by_id(chunk_id):
    """Get a specific chunk by its ID"""
    try:
        user_id = get_current_user_id()
        chunk = vector_store.get_chunk_by_id(chunk_id, user_id=user_id)
        if chunk:
            return jsonify({'success': True, 'chunk': chunk})
        else:
            return jsonify({'success': False, 'error': 'Chunk not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/vector-store/info', methods=['GET'])
def get_vector_store_info():
    """Get information about the vector store"""
    try:
        info = vector_store.get_collection_info()
        return jsonify({'success': True, 'info': info})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    import platform
    
    # Allow configuring port and HTTPS for local development
    port = int(os.getenv('PORT', '5001'))
    # Default to HTTP in dev; HTTPS can be enabled with USE_HTTPS=1
    use_https_env = os.getenv('USE_HTTPS', '0')
    use_https = use_https_env.lower() in ('1', 'true', 'yes')

    ssl_context = 'adhoc' if use_https else None

    # Example URLs for clarity in console output
    scheme = 'https' if use_https else 'http'
    print(f"Starting server on {scheme}://127.0.0.1:{port}")

    # Windows-specific fixes for socket issues
    if platform.system() == 'Windows':
        try:
            # Use threaded=True and disable reloader on Windows to avoid socket issues
            app.run(debug=True, host='127.0.0.1', port=port, ssl_context=ssl_context, 
                   threaded=True, use_reloader=False)
        except OSError as e:
            if e.winerror == 10038:  # Windows socket error
                print("Windows socket error detected, trying alternative configuration...")
                app.run(debug=False, host='127.0.0.1', port=port, ssl_context=ssl_context, 
                       threaded=True, use_reloader=False)
            else:
                raise
        except TypeError:
            # cryptography missing or SSL not supported; fall back to HTTP
            print("HTTPS not available, falling back to HTTP on port", port)
            app.run(debug=True, host='127.0.0.1', port=port, threaded=True, use_reloader=False)
    else:
        # Non-Windows systems
        try:
            app.run(debug=True, host='0.0.0.0', port=port, ssl_context=ssl_context)
        except TypeError:
            # cryptography missing or SSL not supported; fall back to HTTP
            print("HTTPS not available, falling back to HTTP on port", port)
            app.run(debug=True, host='0.0.0.0', port=port)
