# Enhanced Document Chunking and Vector Storage System

## Overview

The RAG system now includes a sophisticated document processing pipeline that intelligently splits documents into chunks and stores them as vectors in ChromaDB for efficient retrieval.

## Key Features

### 1. Enhanced PDF Processing
- **Multi-encoding support**: Handles various text encodings (UTF-8, UTF-16, Latin-1, CP1252)
- **Page-aware extraction**: Preserves page information and markers
- **Error resilience**: Continues processing even if individual pages fail
- **Text cleaning**: Removes artifacts, excessive whitespace, and formatting issues
- **Layout-aware parsing**: Uses pdfplumber for better text extraction with formatting detection
- **Article-based chunking**: Automatically detects and segments documents by Article/Section titles

### 2. Smart Text Chunking
- **Article-based segmentation**: Automatically detects and segments by Article/Section/Chapter/Part titles
- **Article metadata**: Assigns article numbers and titles as metadata tags to each chunk
- **Multi-format support**: Recognizes Article 1, Article I, Section 5, Chapter 3, etc.
- **Arabic support**: Recognizes Arabic article patterns (المادة)
- **Sentence boundary detection**: Splits at natural sentence endings (., !, ?) for fallback
- **Paragraph preservation**: Respects paragraph breaks and structure
- **Overlapping chunks**: 200-character overlap maintains context continuity
- **Configurable chunk size**: Default 1000 characters with smart boundary detection
- **Intelligent fallback**: Falls back to size-based chunking if no article structure is detected

### 3. Rich Metadata System
Each chunk includes comprehensive metadata:
```json
{
  "document_id": "unique-document-id",
  "chunk_index": 0,
  "file_path": "/path/to/document.pdf",
  "file_name": "document.pdf",
  "file_extension": "pdf",
  "chunk_length": 856,
  "total_chunks": 15,
  "chunk_hash": "a1b2c3d4",
  "article_title": "Article 1",
  "article_type": "Article",
  "article_number": "1"
}
```

When article-based chunking is used, additional metadata fields are added:
- `article_title`: Full article title (e.g., "Article 1")
- `article_type`: Type of section (Article, Section, Chapter, Part, المادة)
- `article_number`: The article/section number

### 4. Batch Processing
- **Efficient storage**: Processes chunks in batches of 100 for optimal performance
- **Progress tracking**: Detailed logging of processing steps
- **Error handling**: Graceful handling of individual chunk failures

## Chunking Algorithm

### Step 1: Text Extraction
1. Detect file type (TXT, PDF, DOCX)
2. For PDFs: Use pdfplumber for layout-aware extraction with formatting detection
3. Extract text with appropriate method
4. Clean and normalize text content
5. Add page markers for PDFs (fallback method)

### Step 2: Smart Splitting (Article-Based Detection)
1. **Primary strategy**: Detect article/section titles in the document
   - Look for patterns: "Article 1", "Article I", "Section 5", "Chapter 3", etc.
   - Support for Arabic: "المادة" (Article)
   - Each title marks the beginning of a new chunk
   - Chunk ends immediately before the next article title
   - Extract article metadata (type, number, title)
2. **Fallback strategy**: If no article structure detected, use size-based chunking
   - Find sentence boundaries within chunk size
   - Look for paragraph breaks
   - Find line breaks
   - Split at word boundaries
   - Last resort: Split at exact character limit

### Step 3: Chunk Processing
1. Create unique chunk IDs
2. Generate metadata for each chunk
3. For article chunks: Add article_title, article_type, article_number metadata
4. Calculate chunk statistics (length, hash)
5. Batch for vector storage

## API Endpoints

### Document Chunking
- `POST /api/documents` - Upload and process document
- `GET /api/documents/<id>/chunks` - Get all chunks for a document
- `GET /api/chunks/<chunk_id>` - Get specific chunk details

### Vector Store Information
- `GET /api/vector-store/info` - Get collection statistics
  ```json
  {
    "total_chunks": 1250,
    "average_chunk_size": 847.5,
    "file_types": {
      "pdf": 15,
      "txt": 8,
      "docx": 3
    }
  }
  ```

## Usage Examples

### Processing a PDF Document
```python
from vector_store import VectorStore

vector_store = VectorStore()

# Add document (automatically chunks and embeds)
success = vector_store.add_document("doc-123", "path/to/document.pdf")

# Get all chunks for the document
chunks = vector_store.get_document_chunks("doc-123")

# Search for relevant chunks
results = vector_store.search("your query", top_k=5)
```

### Testing the System
```bash
# Run the chunking test
python test_chunking.py

# Check vector store info via API
curl http://localhost:5000/api/vector-store/info
```

## Configuration Options

### Chunking Parameters
- `chunk_size`: Default 1000 characters
- `overlap`: Default 200 characters
- `sentence_boundary_search`: Last 200 characters of chunk
- `batch_size`: 100 chunks per batch

### Supported File Types
- **TXT**: Plain text files with encoding detection
- **PDF**: PDF documents with page extraction
- **DOCX**: Word documents with table support

## Performance Considerations

### Memory Usage
- Chunks processed in batches to manage memory
- Text cleaning reduces storage requirements
- Efficient metadata storage

### Processing Speed
- Batch processing for ChromaDB operations
- Parallel text extraction where possible
- Progress logging for monitoring

### Storage Optimization
- Compressed vector embeddings
- Efficient metadata structure
- Automatic cleanup of temporary data

## Error Handling

### File Processing Errors
- Graceful handling of corrupted files
- Partial processing when possible
- Detailed error logging

### Chunking Errors
- Fallback splitting strategies
- Minimum chunk size enforcement
- Empty chunk filtering

### Vector Storage Errors
- Batch retry mechanisms
- Individual chunk error isolation
- Database connection recovery

## Monitoring and Debugging

### Logging
The system provides detailed logging for:
- Document processing progress
- Chunk creation statistics
- Vector storage operations
- Error conditions and recovery

### Metrics Available
- Total chunks in database
- Average chunk size
- File type distribution
- Processing time per document
- Error rates and types

## Best Practices

### Document Preparation
1. Use clean, well-formatted documents
2. Avoid scanned PDFs (use OCR first)
3. Ensure text encoding is consistent
4. For legal documents, ensure Article/Section titles are clearly formatted (preferably bold)

### Article-Based Chunking Benefits
Article-based chunking is ideal for:
- **Legal documents** (laws, regulations, contracts)
- **Policy documents** (policies, procedures)
- **Structured documents** with numbered sections
- **Multi-article documents** where each article is a logical unit

This method provides:
- Better context preservation (complete articles together)
- More accurate retrieval (matching by article)
- Structured metadata for filtering and organization
- Natural document boundaries

### Chunk Size Optimization
- **Article-based**: Automatically sized by article content (recommended for legal docs)
- **Small chunks (500-800 chars)**: Better precision, more chunks
- **Medium chunks (800-1200 chars)**: Balanced approach
- **Large chunks (1200-1500 chars)**: Better context, fewer chunks

### Query Optimization
- Use specific, focused queries
- Leverage article metadata for targeted searches (e.g., "Article 1")
- Leverage the overlap for better context
- Consider chunk metadata for filtering

## Troubleshooting

### Common Issues

1. **Empty chunks created**
   - Check source document formatting
   - Verify text extraction is working
   - Review chunking parameters

2. **Poor search results**
   - Adjust chunk size
   - Check text cleaning effectiveness
   - Verify embedding model

3. **Processing errors**
   - Check file permissions
   - Verify ChromaDB is accessible
   - Review error logs

### Debug Commands
```python
# Get detailed collection info
info = vector_store.get_collection_info()
print(info)

# Check specific document chunks
chunks = vector_store.get_document_chunks("document-id")
for chunk in chunks:
    print(f"Chunk {chunk['metadata']['chunk_index']}: {len(chunk['content'])} chars")

# Test chunking algorithm
test_text = "Your test document content..."
chunks = vector_store._split_text_into_chunks(test_text)
```

## Future Enhancements

### Planned Features
- OCR support for scanned PDFs
- Multi-language text processing
- Advanced semantic chunking
- Chunk similarity analysis
- Automatic chunk size optimization

### Performance Improvements
- GPU-accelerated embeddings
- Distributed processing
- Advanced caching strategies
- Real-time chunk updates

