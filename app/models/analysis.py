from datetime import datetime
from app import db
from app.models.user import User
import spacy
import language_tool_python

class Analysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    ats_score = db.Column(db.Float)
    job_description = db.Column(db.Text)  # Add job description column
    
    # Detailed analysis results
    format_issues = db.Column(db.JSON)  # List of format-related issues
    section_issues = db.Column(db.JSON)  # List of missing or problematic sections
    language_issues = db.Column(db.JSON)  # List of language and grammar issues
    missing_keywords = db.Column(db.JSON)  # List of missing keywords
    recommendations = db.Column(db.JSON)  # List of improvement recommendations
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'ats_score': self.ats_score,
            'format_issues': self.format_issues or [],
            'section_issues': self.section_issues or [],
            'language_issues': self.language_issues or [],
            'missing_keywords': self.missing_keywords or [],
            'recommendations': self.recommendations or []
        }
    
    def __repr__(self):
        return f'<Analysis {self.filename}>'
    
    def save_results(self, results):
        """Save analysis results."""
        self.ats_score = results.get('ats_score')
        self.format_issues = results.get('format_issues')
        self.section_issues = results.get('section_issues')
        self.language_issues = results.get('language_issues')
        self.missing_keywords = results.get('missing_keywords')
        self.recommendations = results.get('recommendations')
        self.status = 'completed'
        self.completed_at = datetime.utcnow()
        db.session.commit()
    
    def mark_failed(self, error):
        """Mark analysis as failed with error message."""
        self.status = 'failed'
        if error:
            self.recommendations = {'error': str(error)}
        self.completed_at = datetime.utcnow()
        db.session.commit()

    @staticmethod
    def calculate_ats_score(resume_text, job_description=None):
        """Calculate ATS score using AI-based analysis"""
        try:
            # Initialize score components
            scores = {
                'format': 0.0,
                'keywords': 0.0,
                'structure': 0.0,
                'language': 0.0
            }
            
            # 1. Format Analysis (30% weight)
            format_issues = []
            if not resume_text.strip():
                format_issues.append("Empty resume")
            if len(resume_text) < 100:
                format_issues.append("Resume too short")
            if len(resume_text) > 2000:
                format_issues.append("Resume too long")
            
            # Check for common formatting issues
            if not any(char.isupper() for char in resume_text):
                format_issues.append("No proper capitalization")
            if not any(char.isdigit() for char in resume_text):
                format_issues.append("No numbers/achievements")
            if not any(char in '.,;:!?' for char in resume_text):
                format_issues.append("Poor punctuation")
            
            # Calculate format score (30% weight)
            format_score = max(0, 100 - (len(format_issues) * 10))
            scores['format'] = format_score * 0.3
            
            # 2. Keyword Analysis (40% weight)
            if job_description:
                # Extract keywords from job description using spaCy
                nlp = spacy.load("en_core_web_sm")
                job_doc = nlp(job_description.lower())
                resume_doc = nlp(resume_text.lower())
                
                # Get important keywords (nouns and proper nouns)
                job_keywords = set(token.text for token in job_doc 
                                 if token.pos_ in ['NOUN', 'PROPN'] and len(token.text) > 2)
                resume_keywords = set(token.text for token in resume_doc 
                                    if token.pos_ in ['NOUN', 'PROPN'] and len(token.text) > 2)
                
                # Calculate keyword match score
                if job_keywords:
                    matched_keywords = job_keywords.intersection(resume_keywords)
                    keyword_score = (len(matched_keywords) / len(job_keywords)) * 100
                else:
                    keyword_score = 0
            else:
                # If no job description, check for common resume keywords
                common_keywords = {'experience', 'skills', 'education', 'project', 
                                 'achievement', 'certification', 'leadership'}
                resume_words = set(resume_text.lower().split())
                matched_keywords = common_keywords.intersection(resume_words)
                keyword_score = (len(matched_keywords) / len(common_keywords)) * 100
            
            scores['keywords'] = keyword_score * 0.4
            
            # 3. Structure Analysis (20% weight)
            structure_score = 0
            sections = {
                'contact': ['email', 'phone', 'address', 'linkedin'],
                'summary': ['summary', 'objective', 'profile'],
                'experience': ['experience', 'work', 'employment'],
                'education': ['education', 'degree', 'university'],
                'skills': ['skills', 'expertise', 'competencies']
            }
            
            found_sections = 0
            for section, keywords in sections.items():
                if any(keyword in resume_text.lower() for keyword in keywords):
                    found_sections += 1
            
            structure_score = (found_sections / len(sections)) * 100
            scores['structure'] = structure_score * 0.2
            
            # 4. Language Analysis (10% weight)
            try:
                # Use LanguageTool for grammar and style checking
                tool = language_tool_python.LanguageTool('en-US')
                matches = tool.check(resume_text)
                language_score = max(0, 100 - (len(matches) * 2))
            except Exception:
                language_score = 80  # Default score if language check fails
            scores['language'] = language_score * 0.1
            
            # Calculate final ATS score
            ats_score = sum(scores.values())
            
            # Generate detailed feedback
            feedback = {
                'format_issues': format_issues,
                'keyword_matches': list(matched_keywords) if 'matched_keywords' in locals() else [],
                'missing_sections': [section for section in sections 
                                   if not any(keyword in resume_text.lower() 
                                            for keyword in sections[section])],
                'language_issues': [match.ruleId for match in matches] if 'matches' in locals() else []
            }
            
            return ats_score, feedback
            
        except Exception as e:
            print(f"Error calculating ATS score: {str(e)}")
            return 0, {'error': str(e)} 