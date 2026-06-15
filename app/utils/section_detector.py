import re
from typing import List, Dict

class SectionDetector:
    def __init__(self):
        # Common resume section headers with variations
        self.section_patterns = {
            'contact': r'(?i)^(contact\s*(information)?|personal\s*(details|information))$',
            'summary': r'(?i)^(professional\s*summary|career\s*summary|summary)$',
            'experience': r'(?i)^(work\s*experience|professional\s*experience|employment\s*history)$',
            'education': r'(?i)^(education|academic\s*background|qualifications)$',
            'skills': r'(?i)^(skills|technical\s*skills|core\s*competencies)$',
            'certifications': r'(?i)^(certifications|professional\s*certifications)$',
            'projects': r'(?i)^(projects|key\s*projects|selected\s*projects)$',
            'achievements': r'(?i)^(achievements|accomplishments|awards)$'
        }
        
        # Required sections for a complete resume
        self.required_sections = {'contact', 'experience', 'education', 'skills'}
    
    def detect_sections(self, text: str) -> List[Dict]:
        """
        Detect and validate resume sections.
        
        Args:
            text: Resume text content
            
        Returns:
            List of section issues found
        """
        issues = []
        found_sections = set()
        
        # Split text into lines and process each line
        lines = text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if line matches any section header pattern
            for section_name, pattern in self.section_patterns.items():
                if re.match(pattern, line):
                    found_sections.add(section_name)
                    current_section = section_name
                    break
        
        # Check for missing required sections
        missing_sections = self.required_sections - found_sections
        for section in missing_sections:
            issues.append({
                'section': section,
                'type': 'missing',
                'message': f'Missing required section: {section}'
            })
        
        # Check section order and content
        if 'contact' in found_sections and not self._validate_contact_section(text):
            issues.append({
                'section': 'contact',
                'type': 'incomplete',
                'message': 'Contact section is incomplete or missing key information'
            })
        
        if 'experience' in found_sections and not self._validate_experience_section(text):
            issues.append({
                'section': 'experience',
                'type': 'incomplete',
                'message': 'Experience section is incomplete or missing key information'
            })
        
        if 'education' in found_sections and not self._validate_education_section(text):
            issues.append({
                'section': 'education',
                'type': 'incomplete',
                'message': 'Education section is incomplete or missing key information'
            })
        
        if 'skills' in found_sections and not self._validate_skills_section(text):
            issues.append({
                'section': 'skills',
                'type': 'incomplete',
                'message': 'Skills section is incomplete or missing key information'
            })
        
        return issues
    
    def _validate_contact_section(self, text: str) -> bool:
        """Validate contact information section."""
        # Check for email
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        if not re.search(email_pattern, text):
            return False
        
        # Check for phone number
        phone_pattern = r'(\+\d{1,3}[-\.\s]?)?\(?\d{3}\)?[-\.\s]?\d{3}[-\.\s]?\d{4}'
        if not re.search(phone_pattern, text):
            return False
        
        return True
    
    def _validate_experience_section(self, text: str) -> bool:
        """Validate work experience section."""
        # Check for job titles
        job_title_patterns = [
            r'(?i)(senior|junior|lead|principal)?\s*(software|web|frontend|backend|full\s*stack|data|devops|cloud|security)?\s*(engineer|developer|architect|analyst|specialist)',
            r'(?i)(product|project|technical|team|engineering)?\s*(manager|lead|director)',
            r'(?i)(data|business|financial|marketing|sales)?\s*(scientist|analyst|consultant|advisor)'
        ]
        
        for pattern in job_title_patterns:
            if re.search(pattern, text):
                return True
        
        return False
    
    def _validate_education_section(self, text: str) -> bool:
        """Validate education section."""
        # Check for degree types
        degree_patterns = [
            r'(?i)(bachelor|master|doctor|ph\.?d|mba|b\.?s|m\.?s|b\.?a|m\.?a)',
            r'(?i)(associate|diploma|certificate)'
        ]
        
        for pattern in degree_patterns:
            if re.search(pattern, text):
                return True
        
        return False
    
    def _validate_skills_section(self, text: str) -> bool:
        """Validate skills section."""
        # Check for technical skills
        skill_patterns = [
            r'(?i)(python|java|javascript|typescript|ruby|php|go|rust|c\+\+|c#)',
            r'(?i)(html|css|react|angular|vue|node\.?js|django|flask|spring)',
            r'(?i)(sql|mysql|postgresql|mongodb|redis|aws|azure|gcp)',
            r'(?i)(docker|kubernetes|terraform|ansible|jenkins|git|ci/cd)'
        ]
        
        for pattern in skill_patterns:
            if re.search(pattern, text):
                return True
        
        return False 