import os
import json
import sqlite3
from datetime import datetime

class DocumentManager:
    def __init__(self, db_path='documents.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the SQLite database for document metadata"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                upload_date TEXT,
                content_preview TEXT,
                user_id TEXT
            )
        ''')
        
        # Check if user_id column exists, if not add it
        cursor.execute('PRAGMA table_info(documents)')
        columns = [row[1] for row in cursor.fetchall()]
        if 'user_id' not in columns:
            try:
                cursor.execute('ALTER TABLE documents ADD COLUMN user_id TEXT')
                print("Added user_id column to existing documents table")
            except sqlite3.OperationalError:
                # Column might already exist
                pass
        
        conn.commit()
        conn.close()
    
    def add_document(self, filename, file_path, user_id=None):
        """Add a new document to the database"""
        import uuid
        
        document_id = str(uuid.uuid4())
        file_size = os.path.getsize(file_path)
        upload_date = datetime.now().isoformat()
        
        # Extract content preview (first 200 characters)
        content_preview = self._extract_text_preview(file_path)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO documents (id, filename, file_path, file_size, upload_date, content_preview, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (document_id, filename, file_path, file_size, upload_date, content_preview, user_id))
        
        conn.commit()
        conn.close()
        
        return document_id
    
    def get_document(self, document_id, user_id=None):
        """Get document metadata by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute('SELECT * FROM documents WHERE id = ? AND user_id = ?', (document_id, user_id))
        else:
            cursor.execute('SELECT * FROM documents WHERE id = ?', (document_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'filename': row[1],
                'file_path': row[2],
                'file_size': row[3],
                'upload_date': row[4],
                'content_preview': row[5],
                'user_id': row[6] if len(row) > 6 else None
            }
        return None
    
    def get_all_documents(self, user_id=None):
        """Get all documents for a specific user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute('SELECT * FROM documents WHERE user_id = ? ORDER BY upload_date DESC', (user_id,))
        else:
            cursor.execute('SELECT * FROM documents ORDER BY upload_date DESC')
        rows = cursor.fetchall()
        
        conn.close()
        
        documents = []
        for row in rows:
            documents.append({
                'id': row[0],
                'filename': row[1],
                'file_path': row[2],
                'file_size': row[3],
                'upload_date': row[4],
                'content_preview': row[5],
                'user_id': row[6] if len(row) > 6 else None
            })
        
        return documents
    
    def delete_document(self, document_id, user_id=None):
        """Delete a document"""
        # Get document info first
        doc = self.get_document(document_id, user_id)
        if not doc:
            raise ValueError(f"Document {document_id} not found")
        
        # Delete file from filesystem
        if os.path.exists(doc['file_path']):
            os.remove(doc['file_path'])
        
        # Delete from database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute('DELETE FROM documents WHERE id = ? AND user_id = ?', (document_id, user_id))
        else:
            cursor.execute('DELETE FROM documents WHERE id = ?', (document_id,))
        
        conn.commit()
        conn.close()
    
    def _extract_text_preview(self, file_path):
        """Extract text preview from various file types"""
        try:
            file_extension = file_path.rsplit('.', 1)[1].lower()
            
            if file_extension == 'txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read(200)
                    return content + "..." if len(content) >= 200 else content
            
            elif file_extension == 'pdf':
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    if len(reader.pages) > 0:
                        content = reader.pages[0].extract_text()
                        return content[:200] + "..." if len(content) > 200 else content
                    return "PDF file (no text extracted)"
            
            elif file_extension == 'docx':
                from docx import Document
                doc = Document(file_path)
                content = ""
                for paragraph in doc.paragraphs[:3]:  # First 3 paragraphs
                    content += paragraph.text + " "
                    if len(content) > 200:
                        break
                return content[:200] + "..." if len(content) > 200 else content
            
            else:
                return f"File type: {file_extension}"
                
        except Exception as e:
            return f"Error extracting preview: {str(e)}"
