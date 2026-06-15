import fitz  # PyMuPDF
from docx import Document
import os

class FormatChecker:
    def __init__(self):
        self.standard_fonts = {
            'Arial', 'Times New Roman', 'Calibri', 'Helvetica',
            'Georgia', 'Verdana', 'Cambria', 'Garamond'
        }
    
    def check_format(self, file_path, text):
        """
        Check resume formatting for ATS compatibility.
        
        Args:
            file_path: Path to the resume file
            text: Extracted text content
            
        Returns:
            List of formatting issues found
        """
        issues = []
        
        # Check file type
        if not self._is_supported_format(file_path):
            issues.append({
                'type': 'file_format',
                'message': 'Unsupported file format. Use PDF or DOCX for best ATS compatibility.'
            })
        
        # Check fonts
        font_issues = self._check_fonts(file_path)
        if font_issues:
            issues.extend(font_issues)
        
        # Check for tables
        if self._has_tables(file_path):
            issues.append({
                'type': 'tables',
                'message': 'Resume contains tables which may not be properly parsed by ATS.'
            })
        
        # Check for headers/footers
        if self._has_headers_footers(file_path):
            issues.append({
                'type': 'headers_footers',
                'message': 'Resume contains headers or footers which may not be properly parsed by ATS.'
            })
        
        # Check for columns
        if self._has_columns(file_path):
            issues.append({
                'type': 'columns',
                'message': 'Resume contains columns which may not be properly parsed by ATS.'
            })
        
        # Check for graphics/images
        if self._has_graphics(file_path):
            issues.append({
                'type': 'graphics',
                'message': 'Resume contains graphics or images which may not be properly parsed by ATS.'
            })
        
        return issues
    
    def _is_supported_format(self, file_path):
        """Check if file format is supported."""
        ext = os.path.splitext(file_path)[1].lower()
        return ext in ['.pdf', '.docx', '.doc', '.txt']
    
    def _check_fonts(self, file_path):
        """Check for non-standard fonts."""
        issues = []
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            try:
                doc = fitz.open(file_path)
                fonts = set()
                for page in doc:
                    for font in page.get_fonts():
                        fonts.add(font[3])  # font name is at index 3
                
                non_standard = fonts - self.standard_fonts
                if non_standard:
                    issues.append({
                        'type': 'fonts',
                        'message': f'Non-standard fonts detected: {", ".join(non_standard)}'
                    })
            except Exception:
                pass
        
        return issues
    
    def _has_tables(self, file_path):
        """Check if document contains tables."""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.docx':
            try:
                doc = Document(file_path)
                return len(doc.tables) > 0
            except Exception:
                return False
        
        return False
    
    def _has_headers_footers(self, file_path):
        """Check if document contains headers or footers."""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.docx':
            try:
                doc = Document(file_path)
                return len(doc.sections[0].header.paragraphs) > 0 or \
                       len(doc.sections[0].footer.paragraphs) > 0
            except Exception:
                return False
        
        return False
    
    def _has_columns(self, file_path):
        """Check if document contains columns."""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.docx':
            try:
                doc = Document(file_path)
                for section in doc.sections:
                    if section.start_type == 2:  # Continuous section break
                        return True
                return False
            except Exception:
                return False
        
        return False
    
    def _has_graphics(self, file_path):
        """Check if document contains graphics or images."""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            try:
                doc = fitz.open(file_path)
                for page in doc:
                    if len(page.get_images()) > 0:
                        return True
                return False
            except Exception:
                return False
        
        elif ext == '.docx':
            try:
                doc = Document(file_path)
                return len(doc.inline_shapes) > 0
            except Exception:
                return False
        
        return False 