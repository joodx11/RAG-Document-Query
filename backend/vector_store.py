import chromadb
from chromadb.config import Settings
import os
import PyPDF2
from docx import Document
try:
    from sentence_transformers import SentenceTransformer
except Exception:  # pragma: no cover - allow app to run when sentence-transformers is missing/incompatible
    SentenceTransformer = None
import uuid
import re
import logging
from typing import List, Dict, Tuple, Optional
import hashlib
import requests
from bs4 import BeautifulSoup

class VectorStore:
    def __init__(self, persist_directory="./chroma_db", chunk_size: int = 1000, overlap: int = 200):
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize sentence transformer for embeddings (optional)
        if SentenceTransformer is not None:
            try:
                self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception:
                # If instantiation fails, fall back to no embedder and let Chroma or other paths handle embeddings
                self.embedder = None
        else:
            self.embedder = None
        
        # Default chunking configuration
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def add_document(self, document_id: str, file_path: str, *, user_id: Optional[str] = None, chunk_size: Optional[int] = None, overlap: Optional[int] = None):
        """Add document to vector store with enhanced processing.

        Parameters:
            document_id: Unique ID for the document
            file_path: Path to the file on disk
            chunk_size: Optional override for chunk size
            overlap: Optional override for chunk overlap
        """
        try:
            logging.info(f"Processing document: {file_path}")
            
            # Extract text from file
            text_content = self._extract_text_from_file(file_path)
            
            if not text_content.strip():
                raise ValueError("No text content found in file")
            
            logging.info(f"Extracted {len(text_content)} characters from document")
            
            # Split text into chunks
            effective_chunk_size = chunk_size if chunk_size is not None else self.chunk_size
            effective_overlap = overlap if overlap is not None else self.overlap
            chunks = self._split_text_into_chunks(text_content, chunk_size=effective_chunk_size, overlap=effective_overlap)
            logging.info(f"Created {len(chunks)} chunks from document")
            
            if not chunks:
                raise ValueError("No valid chunks could be created from the document")
            
            # Generate embeddings and store
            chunk_ids = []
            chunk_texts = []
            chunk_metadata = []
            
            # Get file info for metadata
            file_name = os.path.basename(file_path)
            file_extension = file_path.rsplit('.', 1)[1].lower() if '.' in file_path else 'unknown'
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{document_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                chunk_texts.append(chunk)

                # Enhanced metadata (omit None values; cast to supported types)
                metadata = {
                    "document_id": str(document_id),
                    "chunk_index": int(i),
                    "file_path": str(file_path),
                    "file_name": str(file_name),
                    "file_extension": str(file_extension),
                    "chunk_length": int(len(chunk)),
                    "total_chunks": int(len(chunks)),
                    "chunk_hash": hashlib.md5(chunk.encode('utf-8')).hexdigest()[:8]
                }
                if user_id is not None:
                    metadata["user_id"] = str(user_id)
                chunk_metadata.append(metadata)
            
            # Add to ChromaDB in batches for better performance
            batch_size = 100
            for i in range(0, len(chunk_ids), batch_size):
                batch_ids = chunk_ids[i:i + batch_size]
                batch_texts = chunk_texts[i:i + batch_size]
                batch_metadata = chunk_metadata[i:i + batch_size]
                
                self.collection.add(
                    ids=batch_ids,
                    documents=batch_texts,
                    metadatas=batch_metadata
                )
                
                logging.info(f"Added batch {i//batch_size + 1} of {(len(chunk_ids) + batch_size - 1)//batch_size}")
            
            logging.info(f"Successfully added document {document_id} with {len(chunks)} chunks")
            return True
            
        except Exception as e:
            logging.error(f"Error adding document to vector store: {e}")
            return False
    
    def search(self, query, top_k=5, *, user_id: Optional[str] = None):
        """Search for relevant documents"""
        try:
            where_filter = {"user_id": user_id} if user_id else None
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=where_filter
            )
            
            relevant_docs = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    relevant_docs.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] and results['metadatas'][0] else {},
                        'distance': results['distances'][0][i] if results['distances'] and results['distances'][0] else 0
                    })
            
            return relevant_docs
            
        except Exception as e:
            print(f"Error searching vector store: {e}")
            return []
    
    def delete_document(self, document_id, *, user_id: Optional[str] = None):
        """Delete document from vector store"""
        try:
            # Find all chunks for this document
            where_filter = {"document_id": document_id}
            if user_id:
                where_filter["user_id"] = user_id
            results = self.collection.get(where=where_filter)
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
            
            return True
            
        except Exception as e:
            print(f"Error deleting document from vector store: {e}")
            return False
    
    def _extract_text_from_file(self, file_path):
        """Extract text from various file types with enhanced processing"""
        file_extension = file_path.rsplit('.', 1)[1].lower()
        
        if file_extension == 'txt':
            return self._extract_text_from_txt(file_path)
        elif file_extension == 'pdf':
            return self._extract_text_from_pdf(file_path)
        elif file_extension == 'docx':
            return self._extract_text_from_docx(file_path)
        elif file_extension in ['html', 'htm']:
            return self._extract_text_from_html_file(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")

    def add_document_from_url(self, document_id: str, url: str, *, user_id: Optional[str] = None, chunk_size: Optional[int] = None, overlap: Optional[int] = None) -> bool:
        """Fetch a URL, extract cleaned text, chunk, and store.

        This does not require saving the HTML to disk first.
        """
        try:
            logging.info(f"Fetching URL for ingestion: {url}")
            text_content = self._extract_text_from_url(url)
            if not text_content.strip():
                raise ValueError("No text content found at URL")
            
            effective_chunk_size = chunk_size if chunk_size is not None else self.chunk_size
            effective_overlap = overlap if overlap is not None else self.overlap
            chunks = self._split_text_into_chunks(text_content, chunk_size=effective_chunk_size, overlap=effective_overlap)
            if not chunks:
                raise ValueError("No valid chunks could be created from the fetched content")
            
            chunk_ids = []
            chunk_texts = []
            chunk_metadata = []
            
            file_name = url
            file_extension = 'html'
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{document_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                chunk_texts.append(chunk)
                metadata = {
                    "document_id": str(document_id),
                    "chunk_index": int(i),
                    "file_path": str(url),
                    "file_name": str(file_name),
                    "file_extension": str(file_extension),
                    "chunk_length": int(len(chunk)),
                    "total_chunks": int(len(chunks)),
                    "chunk_hash": hashlib.md5(chunk.encode('utf-8')).hexdigest()[:8]
                }
                if user_id is not None:
                    metadata["user_id"] = str(user_id)
                chunk_metadata.append(metadata)
            
            batch_size = 100
            for i in range(0, len(chunk_ids), batch_size):
                self.collection.add(
                    ids=chunk_ids[i:i + batch_size],
                    documents=chunk_texts[i:i + batch_size],
                    metadatas=chunk_metadata[i:i + batch_size]
                )
            
            logging.info(f"Successfully added URL document {document_id} with {len(chunks)} chunks")
            return True
        except Exception as e:
            logging.error(f"Error adding URL document to vector store: {e}")
            return False
    
    def _extract_text_from_txt(self, file_path):
        """Extract text from TXT file with encoding detection"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                        return self._clean_text(content)
                except UnicodeDecodeError:
                    continue
            raise ValueError("Could not decode text file with any supported encoding")
        except Exception as e:
            logging.error(f"Error reading TXT file {file_path}: {e}")
            raise
    
    def _extract_text_from_pdf(self, file_path):
        """Extract text from PDF with enhanced processing"""
        try:
            text_content = []
            page_info = []
            
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                total_pages = len(reader.pages)
                
                for page_num, page in enumerate(reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():  # Only add non-empty pages
                            # Clean and process the text
                            cleaned_text = self._clean_text(page_text)
                            text_content.append(cleaned_text)
                            page_info.append({
                                'page_number': page_num + 1,
                                'text_length': len(cleaned_text)
                            })
                    except Exception as e:
                        logging.warning(f"Error extracting text from page {page_num + 1}: {e}")
                        continue
            
            if not text_content:
                raise ValueError("No text content could be extracted from PDF")
            
            # Combine all pages with page markers
            full_text = ""
            for i, (text, info) in enumerate(zip(text_content, page_info)):
                full_text += f"\n--- PAGE {info['page_number']} ---\n"
                full_text += text + "\n"
            
            return full_text.strip()
            
        except Exception as e:
            logging.error(f"Error reading PDF file {file_path}: {e}")
            raise ValueError(f"Failed to extract text from PDF: {e}")
    
    def _extract_text_from_docx(self, file_path):
        """Extract text from DOCX file with enhanced processing"""
        try:
            doc = Document(file_path)
            text_content = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():  # Skip empty paragraphs
                    cleaned_text = self._clean_text(paragraph.text)
                    text_content.append(cleaned_text)
            
            # Also extract text from tables if present
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(self._clean_text(cell.text))
                    if row_text:
                        text_content.append(" | ".join(row_text))
            
            return "\n".join(text_content)
            
        except Exception as e:
            logging.error(f"Error reading DOCX file {file_path}: {e}")
            raise ValueError(f"Failed to extract text from DOCX: {e}")

    def _extract_text_from_html_file(self, file_path: str) -> str:
        """Extract and clean text from a saved HTML file."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                html = f.read()
            return self._extract_text_from_html(html)
        except Exception as e:
            logging.error(f"Error reading HTML file {file_path}: {e}")
            raise ValueError(f"Failed to extract text from HTML file: {e}")

    def _extract_text_from_url(self, url: str) -> str:
        """Fetch a URL and extract cleaned main-text content with boilerplate removal."""
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RAG-Ingestor/1.0"
            }
            resp = requests.get(url, headers=headers, timeout=20)
            resp.raise_for_status()
            html = resp.text
            return self._extract_text_from_html(html)
        except Exception as e:
            logging.error(f"Error fetching URL {url}: {e}")
            raise ValueError(f"Failed to fetch URL: {e}")

    def _extract_text_from_html(self, html: str) -> str:
        """Parse HTML and remove boilerplate (scripts, styles, nav, footer, ads)."""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            # Remove script/style and boilerplate containers
            for tag in soup(["script", "style", "noscript", "template"]):
                tag.decompose()
            for selector in [
                "header", "footer", "nav", "aside", "form",
                "[role=navigation]", "[role=banner]", "[role=contentinfo]",
                ".sidebar", ".advert", ".ads", ".ad", ".promo", ".cookie", ".modal",
                "#sidebar", "#advert", "#ads", "#ad", "#promo", "#cookie", "#modal"
            ]:
                for el in soup.select(selector):
                    el.decompose()
            
            # Prefer main content if present
            main = soup.select_one('main') or soup.select_one('[role=main]') or soup.body
            if not main:
                main = soup
            
            texts = []
            for tag in main.find_all(["h1", "h2", "h3", "h4", "p", "li"]):
                text = tag.get_text(separator=" ", strip=True)
                if text and len(text.split()) >= 3:
                    texts.append(text)
            cleaned = "\n".join(texts)
            return self._clean_text(cleaned)
        except Exception as e:
            logging.error(f"Error parsing HTML: {e}")
            raise ValueError(f"Failed to parse HTML: {e}")
    
    def _clean_text(self, text):
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might interfere with processing
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Normalize line breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        # Remove page numbers and headers/footers (common patterns)
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'Page \d+', '', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def _split_text_into_chunks(self, text, chunk_size=1000, overlap=200):
        """Split text into overlapping chunks with smart boundary detection"""
        if not text or len(text) < chunk_size:
            return [text] if text.strip() else []
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            if end >= len(text):
                # Last chunk
                chunk = text[start:].strip()
                if chunk:
                    chunks.append(chunk)
                break
            
            # Find the best split point within the chunk
            split_point = self._find_best_split_point(text, start, end)
            
            chunk = text[start:split_point].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = max(split_point - overlap, start + chunk_size // 2)
        
        return chunks
    
    def _find_best_split_point(self, text, start, end):
        """Find the best point to split text, preferring sentence boundaries"""
        # Look for sentence endings (., !, ?)
        sentence_endings = ['.', '!', '?', '\n\n']
        
        # Search within the last 200 characters of the chunk
        search_start = max(end - 200, start + 100)
        
        for ending in sentence_endings:
            # Find the last occurrence of the sentence ending
            pos = text.rfind(ending, search_start, end)
            if pos > search_start:
                return pos + 1
        
        # If no sentence boundary found, look for paragraph breaks
        paragraph_break = text.rfind('\n\n', search_start, end)
        if paragraph_break > search_start:
            return paragraph_break + 2
        
        # Look for line breaks
        line_break = text.rfind('\n', search_start, end)
        if line_break > search_start:
            return line_break + 1
        
        # Look for common word boundaries (spaces, punctuation)
        word_boundaries = [' ', ',', ';', ':', '-']
        for boundary in word_boundaries:
            pos = text.rfind(boundary, search_start, end)
            if pos > search_start:
                return pos + 1
        
        # If no good boundary found, split at the original end
        return end
    
    def get_collection_info(self):
        """Get information about the collection"""
        try:
            count = self.collection.count()
            
            # Get sample of documents to analyze
            sample_results = self.collection.get(limit=100)
            
            # Analyze chunk sizes
            chunk_sizes = []
            file_types = {}
            
            if sample_results['metadatas']:
                for metadata in sample_results['metadatas']:
                    if 'chunk_length' in metadata:
                        chunk_sizes.append(metadata['chunk_length'])
                    if 'file_extension' in metadata:
                        ext = metadata['file_extension']
                        file_types[ext] = file_types.get(ext, 0) + 1
            
            avg_chunk_size = sum(chunk_sizes) / len(chunk_sizes) if chunk_sizes else 0
            
            return {
                "total_chunks": count,
                "collection_name": self.collection.name,
                "average_chunk_size": round(avg_chunk_size, 2),
                "file_types": file_types,
                "sample_size": len(chunk_sizes)
            }
        except Exception as e:
            logging.error(f"Error getting collection info: {e}")
            return {"error": str(e)}
    
    def get_document_chunks(self, document_id, *, user_id: Optional[str] = None):
        """Get all chunks for a specific document"""
        try:
            where_filter = {"document_id": document_id}
            if user_id:
                where_filter["user_id"] = user_id
            results = self.collection.get(where=where_filter)
            
            chunks = []
            if results['documents']:
                for i, doc in enumerate(results['documents']):
                    chunks.append({
                        'content': doc,
                        'metadata': results['metadatas'][i] if results['metadatas'] else {},
                        'chunk_id': results['ids'][i] if results['ids'] else f"{document_id}_chunk_{i}"
                    })
            
            return chunks
        except Exception as e:
            logging.error(f"Error getting document chunks: {e}")
            return []
    
    def get_chunk_by_id(self, chunk_id, *, user_id: Optional[str] = None):
        """Get a specific chunk by its ID"""
        try:
            results = self.collection.get(ids=[chunk_id])
            
            if results['documents'] and len(results['documents']) > 0:
                # If user_id provided, ensure ownership matches
                if user_id and results['metadatas'] and len(results['metadatas']) > 0:
                    if results['metadatas'][0].get('user_id') != user_id:
                        return None
                return {
                    'content': results['documents'][0],
                    'metadata': results['metadatas'][0] if results['metadatas'] else {},
                    'chunk_id': chunk_id
                }
            return None
        except Exception as e:
            logging.error(f"Error getting chunk by ID: {e}")
            return None
