import re
from typing import List, Dict, Any

class SectionDetector:
    def __init__(self):
        self.required_sections = {
            'contact': ['contact', 'address', 'phone', 'email', 'linkedin'],
            'summary': ['summary', 'objective', 'profile'],
            'experience': ['experience', 'work history', 'employment'],
            'education': ['education', 'academic', 'qualifications'],
            'skills': ['skills', 'technical skills', 'competencies']
        }
        self.issues = []
    
    def detect_sections(self, text: str) -> List[Dict[str, Any]]:
        """
        Detect missing sections in the resume.
        
        Args:
            text: Extracted text from the resume
            
        Returns:
            List of missing sections and their importance
        """
        self.issues = []
        text_lower = text.lower()
        
        for section, keywords in self.required_sections.items():
            found = False
            for keyword in keywords:
                if re.search(rf'\b{keyword}\b', text_lower):
                    found = True
                    break
            
            if not found:
                self.issues.append({
                    'type': 'missing_section',
                    'section': section,
                    'message': f'Missing section: {section.capitalize()}',
                    'severity': 'high' if section in ['contact', 'experience', 'education'] else 'medium'
                })
        
        return self.issues
    
    def get_section_content(self, text: str, section: str) -> str:
        """
        Extract content for a specific section.
        
        Args:
            text: Full resume text
            section: Section to extract
            
        Returns:
            Extracted section content
        """
        if section not in self.required_sections:
            return ""
        
        # Create a pattern to match the section and its content
        pattern = r'(?i)(' + '|'.join(self.required_sections[section]) + r')[^a-zA-Z]*([\s\S]*?)(?=\n\s*\n|$)'
        match = re.search(pattern, text)
        
        if match:
            return match.group(2).strip()
        return "" 