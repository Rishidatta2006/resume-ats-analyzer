import fitz
import re
from typing import List, Dict, Any

class FormatChecker:
    def __init__(self):
        self.issues = []
    
    def check_format(self, file_path: str, text: str) -> List[Dict[str, Any]]:
        """
        Check for ATS-unfriendly formatting in the resume.
        
        Args:
            file_path: Path to the resume file
            text: Extracted text from the resume
            
        Returns:
            List of formatting issues found
        """
        self.issues = []
        
        # Check for tables in PDF
        if file_path.lower().endswith('.pdf'):
            self._check_pdf_tables(file_path)
        
        # Check for special characters and emojis
        self._check_special_characters(text)
        
        # Check for excessive formatting
        self._check_formatting(text)
        
        return self.issues
    
    def _check_pdf_tables(self, file_path: str):
        """Check for tables in PDF files."""
        try:
            doc = fitz.open(file_path)
            for page in doc:
                # Look for table-like structures (multiple lines with similar spacing)
                tables = page.find_tables()
                if tables.tables:
                    self.issues.append({
                        'type': 'table',
                        'message': 'Contains tables - may confuse ATS',
                        'severity': 'high'
                    })
                    break
        except Exception as e:
            self.issues.append({
                'type': 'error',
                'message': f'Error checking PDF tables: {str(e)}',
                'severity': 'error'
            })
    
    def _check_special_characters(self, text: str):
        """Check for special characters and emojis."""
        # Check for emojis and special symbols
        emoji_pattern = re.compile("["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map symbols
            u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
            u"\U00002500-\U00002BEF"  # Chinese char
            u"\U00002702-\U000027B0"
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            u"\U0001f926-\U0001f937"
            u"\U00010000-\U0010ffff"
            u"\u2640-\u2642"
            u"\u2600-\u2B55"
            u"\u200d"
            u"\u23cf"
            u"\u23e9"
            u"\u231a"
            u"\ufe0f"  # dingbats
            u"\u3030"
            "]+", flags=re.UNICODE)
        
        if emoji_pattern.search(text):
            self.issues.append({
                'type': 'special_characters',
                'message': 'Contains emojis or special characters - may not be ATS-friendly',
                'severity': 'medium'
            })
    
    def _check_formatting(self, text: str):
        """Check for excessive formatting."""
        # Check for multiple consecutive newlines
        if '\n\n\n' in text:
            self.issues.append({
                'type': 'formatting',
                'message': 'Contains excessive line breaks - may affect ATS parsing',
                'severity': 'low'
            })
        
        # Check for headers/footers (common in PDFs)
        if 'Page' in text and ('of' in text or '©' in text):
            self.issues.append({
                'type': 'formatting',
                'message': 'Contains headers/footers - may affect ATS parsing',
                'severity': 'medium'
            }) 