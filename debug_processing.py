#!/usr/bin/env python3
"""
Debug script to identify and fix document processing issues
"""

import os
import sys
import traceback
from pathlib import Path

# Add backend to path
sys.path.append('backend')

def test_dependencies():
    """Test if all required dependencies are available"""
    print("Testing Dependencies...")
    print("=" * 40)
    
    dependencies = [
        ('chromadb', 'ChromaDB'),
        ('sentence_transformers', 'SentenceTransformers'),
        ('PyPDF2', 'PyPDF2'),
        ('docx', 'python-docx'),
        ('openai', 'OpenAI')
    ]
    
    missing = []
    for module, name in dependencies:
        try:
            __import__(module)
            print(f"✓ {name}")
        except ImportError as e:
            print(f"✗ {name} - {e}")
            missing.append(name)
    
    return len(missing) == 0, missing

def test_file_processing():
    """Test processing the uploaded PDF file"""
    print("\nTesting File Processing...")
    print("=" * 40)
    
    # Find the uploaded PDF file
    uploads_dir = Path('uploads')
    pdf_files = list(uploads_dir.glob('*.pdf'))
    
    if not pdf_files:
        print("✗ No PDF files found in uploads directory")
        return False
    
    pdf_file = pdf_files[0]
    print(f"Found PDF: {pdf_file}")
    
    try:
        # Test basic PDF reading
        import PyPDF2
        with open(pdf_file, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            print(f"✓ PDF has {len(reader.pages)} pages")
            
            # Try to extract text from first page
            if len(reader.pages) > 0:
                page_text = reader.pages[0].extract_text()
                print(f"✓ First page text length: {len(page_text)} characters")
                if page_text.strip():
                    print(f"✓ Sample text: {page_text[:100]}...")
                    return True
                else:
                    print("✗ No text extracted from first page")
                    return False
            else:
                print("✗ PDF has no pages")
                return False
                
    except Exception as e:
        print(f"✗ Error reading PDF: {e}")
        traceback.print_exc()
        return False

def test_vector_store():
    """Test vector store initialization and operations"""
    print("\nTesting Vector Store...")
    print("=" * 40)
    
    try:
        from vector_store import VectorStore
        
        # Initialize vector store
        print("Initializing vector store...")
        vector_store = VectorStore()
        print("✓ Vector store initialized")
        
        # Test collection info
        info = vector_store.get_collection_info()
        print(f"✓ Collection info: {info}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error with vector store: {e}")
        traceback.print_exc()
        return False

def test_full_processing():
    """Test the complete document processing pipeline"""
    print("\nTesting Full Processing Pipeline...")
    print("=" * 40)
    
    try:
        from vector_store import VectorStore
        
        # Find the uploaded PDF file
        uploads_dir = Path('uploads')
        pdf_files = list(uploads_dir.glob('*.pdf'))
        
        if not pdf_files:
            print("✗ No PDF files found")
            return False
        
        pdf_file = pdf_files[0]
        print(f"Processing: {pdf_file}")
        
        # Initialize vector store
        vector_store = VectorStore()
        
        # Test text extraction
        print("Extracting text...")
        text_content = vector_store._extract_text_from_file(str(pdf_file))
        print(f"✓ Extracted {len(text_content)} characters")
        
        if not text_content.strip():
            print("✗ No text content extracted")
            return False
        
        # Test chunking
        print("Creating chunks...")
        chunks = vector_store._split_text_into_chunks(text_content)
        print(f"✓ Created {len(chunks)} chunks")
        
        if not chunks:
            print("✗ No chunks created")
            return False
        
        # Show sample chunk
        print(f"✓ Sample chunk: {chunks[0][:100]}...")
        
        return True
        
    except Exception as e:
        print(f"✗ Error in full processing: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all diagnostic tests"""
    print("RAG System Diagnostic Tool")
    print("=" * 50)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("File Processing", test_file_processing),
        ("Vector Store", test_vector_store),
        ("Full Processing", test_full_processing)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("DIAGNOSTIC RESULTS:")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed! The system should work correctly.")
    else:
        print("\n❌ Some tests failed. Please check the error messages above.")
        print("\nCommon fixes:")
        print("1. Install missing dependencies: pip install -r requirements.txt")
        print("2. Check PDF file integrity")
        print("3. Verify file permissions")

if __name__ == "__main__":
    main()

