import re
from typing import List, Dict, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import spacy
import numpy as np

class JobMatcher:
    def __init__(self):
        # Load spaCy model for NLP processing
        self.nlp = spacy.load('en_core_web_sm')
        
        # Keywords to ignore in matching
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'if', 'because', 'as', 'what',
            'when', 'where', 'how', 'which', 'who', 'whom', 'whose', 'why',
            'can', 'will', 'just', 'should', 'now', 'then', 'there', 'here',
            'this', 'that', 'these', 'those', 'am', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'doing', 'would', 'should', 'could', 'ought', 'i\'m', 'you\'re',
            'he\'s', 'she\'s', 'it\'s', 'we\'re', 'they\'re', 'i\'ve', 'you\'ve',
            'we\'ve', 'they\'ve', 'i\'d', 'you\'d', 'he\'d', 'she\'d', 'we\'d',
            'they\'d', 'i\'ll', 'you\'ll', 'he\'ll', 'she\'ll', 'we\'ll', 'they\'ll',
            'isn\'t', 'aren\'t', 'wasn\'t', 'weren\'t', 'hasn\'t', 'haven\'t',
            'hadn\'t', 'doesn\'t', 'don\'t', 'didn\'t', 'won\'t', 'wouldn\'t',
            'shan\'t', 'shouldn\'t', 'can\'t', 'cannot', 'couldn\'t', 'mustn\'t'
        }
    
    def match_resume(self, resume_text: str, job_description: str) -> Tuple[float, List[Dict]]:
        """
        Match resume content against job description.
        
        Args:
            resume_text: Text content of the resume
            job_description: Text content of the job description
            
        Returns:
            Tuple of (match score, missing keywords)
        """
        # Preprocess texts
        resume_tokens = self._preprocess_text(resume_text)
        job_tokens = self._preprocess_text(job_description)
        
        # Calculate TF-IDF vectors
        vectorizer = TfidfVectorizer(stop_words=list(self.stop_words))
        try:
            tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        except ValueError:
            similarity = 0.0
        
        # Extract keywords from job description
        job_keywords = self._extract_keywords(job_description)
        
        # Find missing keywords
        missing_keywords = []
        for keyword in job_keywords:
            if keyword.lower() not in resume_tokens:
                missing_keywords.append({
                    'keyword': keyword,
                    'importance': 'high' if keyword in job_keywords[:10] else 'medium'
                })
        
        return similarity, missing_keywords
    
    def _preprocess_text(self, text: str) -> set:
        """Preprocess text for matching."""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and numbers
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        
        # Tokenize and remove stop words
        doc = self.nlp(text)
        tokens = {token.text for token in doc if not token.is_stop and len(token.text) > 2}
        
        return tokens
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text."""
        # Process text with spaCy
        doc = self.nlp(text)
        
        # Extract nouns and noun phrases
        keywords = []
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) <= 3:  # Limit to 3-word phrases
                keywords.append(chunk.text)
        
        # Extract named entities
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT', 'TECH', 'SKILL']:
                keywords.append(ent.text)
        
        # Extract verbs and adjectives
        for token in doc:
            if token.pos_ in ['VERB', 'ADJ'] and not token.is_stop:
                keywords.append(token.text)
        
        # Remove duplicates and sort by frequency
        keyword_freq = {}
        for keyword in keywords:
            keyword_freq[keyword] = keyword_freq.get(keyword, 0) + 1
        
        sorted_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)
        return [kw for kw, _ in sorted_keywords] 