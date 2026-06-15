import os
from app.utils.text_extractor import TextExtractor

def test_text_extraction(file_path):
    """Test text extraction from a file."""
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    print(f"\nTesting file: {file_path}")
    print("-" * 50)
    
    try:
        text = TextExtractor.extract_text(file_path)
        if text:
            print("Text extraction successful!")
            print("\nFirst 200 characters of extracted text:")
            print("-" * 50)
            print(text[:200] + "...")
        else:
            print("Text extraction failed - no text was extracted")
    except Exception as e:
        print(f"Error during text extraction: {str(e)}")

if __name__ == "__main__":
    # Test with different file types
    test_files = [
        "test.pdf",    # PDF file
        "test.docx",   # DOCX file
        "test.doc"     # DOC file
    ]
    
    for file in test_files:
        test_text_extraction(file) 