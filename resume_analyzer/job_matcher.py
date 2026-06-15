from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
from typing import List, Dict, Any, Tuple

class JobMatcher:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english')
    
    def match_resume(self, resume_text: str, job_description: str) -> Tuple[float, List[Dict[str, Any]]]:
        """
        Compare resume with job description and find missing keywords.
        
        Args:
            resume_text: Extracted text from the resume
            job_description: Job description text
            
        Returns:
            Tuple of (similarity score, list of missing keywords)
        """
        # Clean and prepare texts
        resume_clean = self._clean_text(resume_text)
        jd_clean = self._clean_text(job_description)
        
        # Calculate similarity
        try:
            tfidf_matrix = self.vectorizer.fit_transform([resume_clean, jd_clean])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        except Exception as e:
            similarity = 0.0
        
        # Extract keywords from job description
        jd_keywords = self._extract_keywords(jd_clean)
        resume_keywords = self._extract_keywords(resume_clean)
        
        # Find missing keywords
        missing_keywords = []
        for keyword in jd_keywords:
            if keyword not in resume_keywords:
                missing_keywords.append({
                    'keyword': keyword,
                    'message': f'Missing keyword: {keyword}',
                    'severity': 'medium'
                })
        
        return similarity, missing_keywords
    
    def _clean_text(self, text: str) -> str:
        """Clean text for analysis."""
        # Remove special characters and extra whitespace
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.lower()
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text."""
        # Simple keyword extraction - can be enhanced with NLP
        words = text.split()
        # Filter out common words and get unique words
        stop_words = {'the', 'and', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        keywords = [word for word in words if word not in stop_words and len(word) > 3]
        return list(set(keywords)) 