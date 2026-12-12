import json
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional

class PythonDocumentManager:
    def __init__(self, data_dir='data'):
        """Initialize Python-based document manager"""
        self.data_dir = data_dir
        self.documents_file = os.path.join(data_dir, 'documents.json')
        self.ensure_data_directory()
        self.load_documents()
    
    def ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        os.makedirs(self.data_dir, exist_ok=True)
    
    def load_documents(self):
        """Load documents from JSON file"""
        if os.path.exists(self.documents_file):
            try:
                with open(self.documents_file, 'r', encoding='utf-8') as f:
                    self.documents = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.documents = {}
        else:
            self.documents = {}
    
    def save_documents(self):
        """Save documents to JSON file"""
        with open(self.documents_file, 'w', encoding='utf-8') as f:
            json.dump(self.documents, f, indent=2, ensure_ascii=False)
    
    def add_document(self, filename: str, file_path: str, user_id: Optional[str] = None) -> str:
        """Add a new document to the storage"""
        document_id = str(uuid.uuid4())
        file_size = os.path.getsize(file_path)
        upload_date = datetime.now().isoformat()
        
        # Extract content preview (first 200 characters)
        content_preview = self._extract_text_preview(file_path)
        
        self.documents[document_id] = {
            'id': document_id,
            'filename': filename,
            'file_path': file_path,
            'file_size': file_size,
            'upload_date': upload_date,
            'content_preview': content_preview,
            'user_id': user_id
        }
        
        self.save_documents()
        return document_id
    
    def get_document(self, document_id: str, user_id: Optional[str] = None) -> Optional[Dict]:
        """Get document metadata by ID"""
        if document_id not in self.documents:
            return None
        
        doc = self.documents[document_id]
        
        # Check user ownership if user_id is provided
        if user_id and doc.get('user_id') != user_id:
            return None
        
        return doc.copy()
    
    def get_all_documents(self, user_id: Optional[str] = None) -> List[Dict]:
        """Get all documents for a specific user"""
        if user_id:
            # Filter by user_id
            user_documents = [
                doc.copy() for doc in self.documents.values()
                if doc.get('user_id') == user_id
            ]
        else:
            # Return all documents (admin access)
            user_documents = [doc.copy() for doc in self.documents.values()]
        
        # Sort by upload date (newest first)
        user_documents.sort(key=lambda x: x['upload_date'], reverse=True)
        return user_documents
    
    def delete_document(self, document_id: str, user_id: Optional[str] = None) -> bool:
        """Delete a document"""
        if document_id not in self.documents:
            return False
        
        doc = self.documents[document_id]
        
        # Check user ownership if user_id is provided
        if user_id and doc.get('user_id') != user_id:
            return False
        
        # Delete file from filesystem
        if os.path.exists(doc['file_path']):
            try:
                os.remove(doc['file_path'])
            except OSError:
                pass  # File might already be deleted
        
        # Remove from documents storage
        del self.documents[document_id]
        self.save_documents()
        return True
    
    def search_documents(self, query: str, user_id: Optional[str] = None) -> List[Dict]:
        """Search documents by filename or content preview"""
        query_lower = query.lower()
        results = []
        
        for doc in self.documents.values():
            # Check user ownership if user_id is provided
            if user_id and doc.get('user_id') != user_id:
                continue
            
            # Search in filename and content preview
            if (query_lower in doc['filename'].lower() or 
                query_lower in (doc.get('content_preview') or '').lower()):
                results.append(doc.copy())
        
        return results
    
    def get_user_document_stats(self, user_id: str) -> Dict:
        """Get document statistics for a specific user"""
        user_docs = self.get_all_documents(user_id)
        total_size = sum(doc['file_size'] for doc in user_docs)
        
        return {
            'total_documents': len(user_docs),
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'latest_upload': user_docs[0]['upload_date'] if user_docs else None
        }
    
    def get_all_stats(self) -> Dict:
        """Get overall document statistics"""
        total_docs = len(self.documents)
        total_size = sum(doc['file_size'] for doc in self.documents.values())
        users_with_docs = len(set(doc.get('user_id') for doc in self.documents.values() if doc.get('user_id')))
        
        return {
            'total_documents': total_docs,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'users_with_documents': users_with_docs
        }
    
    def _extract_text_preview(self, file_path: str) -> str:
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
