# Article-Based Chunking System Update

## Summary

The RAG system has been enhanced with intelligent article-based chunking that automatically detects and segments documents by Article/Section titles. This improves answer quality by preserving complete articles together and providing better metadata for retrieval.

## What Changed

### 1. Enhanced PDF Processing
- **Added pdfplumber**: Better text extraction with layout-aware processing
- **Detects article patterns**: Identifies "Article 1", "Section 5", "Chapter 3", etc.
- **Arabic support**: Recognizes Arabic article patterns (المادة)
- **Automatic title marking**: Adds markers to identify article boundaries

### 2. Smart Chunking Algorithm
The system now uses a two-tier chunking approach:

**Primary Strategy (Article-Based)**:
- Scans the document for article/section titles
- Creates one chunk per article
- Each chunk ends immediately before the next article title
- Extracts article metadata (type, number, title)

**Fallback Strategy (Size-Based)**:
- If no article structure is detected, uses the original size-based chunking
- Maintains sentence boundary detection
- Preserves paragraph breaks

### 3. Enhanced Metadata
Chunks now include article information:
```json
{
  "document_id": "...",
  "chunk_index": 0,
  "article_title": "Article 1",
  "article_type": "Article",
  "article_number": "1",
  ...
}
```

### 4. Pattern Recognition
The system recognizes:
- **English**: Article 1, Article I, Section 5, Chapter 3, Part 2
- **Arabic**: المادة 1, المادة الأول
- **Roman numerals**: Article I, Article IV, Section XII
- **Numbers**: Article 1, Section 23

## How It Works

1. **Document Upload**: PDF is processed using pdfplumber for better layout parsing
2. **Pattern Detection**: System scans for article/section title patterns
3. **Segmentation**: Text is split at article boundaries
4. **Metadata Extraction**: Article type, number, and title are extracted and stored
5. **Fallback**: If no article structure is found, uses size-based chunking

## Benefits

1. **Better Context**: Complete articles are preserved together
2. **Accurate Retrieval**: Search returns relevant articles as units
3. **Structured Metadata**: Article information enables targeted filtering
4. **Natural Boundaries**: Uses document structure instead of arbitrary size limits
5. **Improved Answers**: Better context leads to more accurate AI responses

## Usage

No changes required! The system automatically detects article structures and switches to article-based chunking. If you upload a legal document with "Article 1", "Article 2", etc., it will automatically:
- Create one chunk per article
- Store article metadata
- Enable better search and retrieval

For documents without article structure, the system falls back to the original size-based chunking.

## Files Modified

1. `backend/vector_store.py`: Added article detection and chunking logic
2. `requirements.txt`: Added pdfplumber==0.9.0
3. `CHUNKING_SYSTEM.md`: Updated documentation with article-based features

## Testing

To test the new system:
1. Upload a legal document with clear article titles (e.g., "Article 1", "Article 2")
2. Check the chunk metadata for `article_title`, `article_type`, and `article_number` fields
3. Query the document - you should get better, more contextually complete answers

