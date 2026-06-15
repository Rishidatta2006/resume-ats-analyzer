import fitz  # PyMuPDF
import docx
import os
from typing import Tuple, Optional

class TextExtractor:
    @staticmethod
    def extract_text(file_path: str) -> Tuple[str, Optional[str]]:
        """
        Extract text from a PDF or DOCX file.
        
        Args:
            file_path: Path to the resume file
            
        Returns:
            Tuple of (extracted text, error message if any)
        """
        try:
            # Get file extension
            _, ext = os.path.splitext(file_path)
            ext = ext.lower()
            
            if ext == '.pdf':
                return TextExtractor._extract_pdf(file_path)
            elif ext == '.docx':
                return TextExtractor._extract_docx(file_path)
            else:
                return "", f"Unsupported file type: {ext}"
                
        except Exception as e:
            return "", f"Error extracting text: {str(e)}"
    
    @staticmethod
    def _extract_pdf(file_path: str) -> Tuple[str, Optional[str]]:
        """Extract text from PDF file."""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            return text, None
        except Exception as e:
            return "", f"Error extracting PDF: {str(e)}"
    
    @staticmethod
    def _extract_docx(file_path: str) -> Tuple[str, Optional[str]]:
        """Extract text from DOCX file."""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text, None
        except Exception as e:
            return "", f"Error extracting DOCX: {str(e)}" 