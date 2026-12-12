#!/usr/bin/env python3
"""
Test script for enhanced document chunking and vector storage
This script demonstrates the improved PDF processing and chunking capabilities
"""

import os
import sys
import logging
from pathlib import Path

# Add backend to path
sys.path.append('backend')

from vector_store import VectorStore
from document_manager import DocumentManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_text_chunking():
    """Test the text chunking functionality"""
    print("Testing Text Chunking Functionality")
    print("=" * 50)
    
    vector_store = VectorStore()
    
    # Sample text for testing
    sample_text = """
    This is a sample document for testing the chunking functionality. 
    It contains multiple sentences and paragraphs to demonstrate how the system 
    splits text into meaningful chunks.
    
    The chunking algorithm should respect sentence boundaries and create 
    overlapping chunks to maintain context. This is important for maintaining 
    the semantic meaning of the text when it's split into smaller pieces.
    
    Each chunk should be approximately 1000 characters long, with a 200 character 
    overlap between consecutive chunks. This ensures that important information 
    that spans across chunk boundaries is not lost.
    
    The system should also handle various types of content including:
    - Regular paragraphs
    - Lists and bullet points
    - Technical documentation
    - Academic papers
    - And other structured content.
    
    By maintaining proper chunking boundaries, the vector search will be more 
    effective and the RAG system will provide better answers to user queries.
    """
    
    # Test chunking
    chunks = vector_store._split_text_into_chunks(sample_text, chunk_size=200, overlap=50)
    
    print(f"Original text length: {len(sample_text)} characters")
    print(f"Number of chunks created: {len(chunks)}")
    print("\nChunks:")
    
    for i, chunk in enumerate(chunks):
        print(f"\n--- Chunk {i+1} ({len(chunk)} chars) ---")
        print(chunk[:100] + "..." if len(chunk) > 100 else chunk)
    
    return len(chunks) > 1

def test_pdf_processing():
    """Test PDF processing if a sample PDF is available"""
    print("\nTesting PDF Processing")
    print("=" * 50)
    
    # Look for sample PDF files
    sample_files = []
    for ext in ['pdf', 'txt', 'docx']:
        files = list(Path('.').glob(f'*.{ext}'))
        sample_files.extend(files)
    
    if not sample_files:
        print("No sample files found. Please add a sample PDF, TXT, or DOCX file to test.")
        return False
    
    vector_store = VectorStore()
    
    for file_path in sample_files[:1]:  # Test only the first file
        print(f"\nProcessing: {file_path}")
        
        try:
            # Extract text
            text_content = vector_store._extract_text_from_file(str(file_path))
            print(f"Extracted {len(text_content)} characters")
            
            # Create chunks
            chunks = vector_store._split_text_into_chunks(text_content)
            print(f"Created {len(chunks)} chunks")
            
            # Show first few chunks
            for i, chunk in enumerate(chunks[:3]):
                print(f"\n--- Chunk {i+1} ({len(chunk)} chars) ---")
                print(chunk[:150] + "..." if len(chunk) > 150 else chunk)
            
            return True
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return False
    
    return False

def test_vector_store_operations():
    """Test vector store operations"""
    print("\nTesting Vector Store Operations")
    print("=" * 50)
    
    try:
        vector_store = VectorStore()
        
        # Get collection info
        info = vector_store.get_collection_info()
        print("Vector Store Info:")
        for key, value in info.items():
            print(f"  {key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"Error testing vector store: {e}")
        return False

def create_sample_text_file():
    """Create a sample text file for testing"""
    sample_content = """
    RAG Document Processing System
    
    This document demonstrates the enhanced document processing capabilities
    of the RAG system. The system now includes:
    
    1. Improved PDF text extraction with page markers
    2. Smart text chunking with sentence boundary detection
    3. Enhanced metadata for each chunk
    4. Better error handling and logging
    
    The chunking algorithm uses several strategies to find optimal split points:
    - Sentence endings (periods, exclamation marks, question marks)
    - Paragraph breaks
    - Line breaks
    - Word boundaries
    
    This ensures that chunks maintain semantic coherence and context is preserved
    across chunk boundaries through overlapping regions.
    
    The vector database stores each chunk with comprehensive metadata including:
    - Document ID and chunk index
    - File information (name, extension, path)
    - Chunk statistics (length, hash)
    - Processing timestamps
    
    This enhanced system provides better search results and more accurate
    answers to user queries through the RAG (Retrieval-Augmented Generation)
    approach.
    """
    
    sample_file = Path("sample_document.txt")
    sample_file.write_text(sample_content)
    print(f"Created sample document: {sample_file}")
    return sample_file

def main():
    """Run all tests"""
    print("Enhanced RAG System - Chunking and Vector Storage Tests")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 3
    
    # Test 1: Text chunking
    if test_text_chunking():
        tests_passed += 1
        print("✓ Text chunking test passed")
    else:
        print("✗ Text chunking test failed")
    
    # Test 2: Create sample file and test processing
    sample_file = create_sample_text_file()
    if test_pdf_processing():
        tests_passed += 1
        print("✓ Document processing test passed")
    else:
        print("✗ Document processing test failed")
    
    # Test 3: Vector store operations
    if test_vector_store_operations():
        tests_passed += 1
        print("✓ Vector store operations test passed")
    else:
        print("✗ Vector store operations test failed")
    
    # Cleanup
    if sample_file.exists():
        sample_file.unlink()
        print(f"Cleaned up sample file: {sample_file}")
    
    print("\n" + "=" * 60)
    print(f"Tests completed: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! The enhanced chunking system is working correctly.")
    else:
        print("❌ Some tests failed. Please check the error messages above.")
    
    print("\nNext steps:")
    print("1. Upload documents through the web interface")
    print("2. Check the vector store info endpoint: GET /api/vector-store/info")
    print("3. View document chunks: GET /api/documents/<id>/chunks")
    print("4. Test the RAG query functionality")

if __name__ == "__main__":
    main()

