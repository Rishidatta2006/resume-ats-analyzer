from app.utils.text_extractor import TextExtractor
from app.utils.format_checker import FormatChecker
from app.utils.section_detector import SectionDetector
from app.utils.job_matcher import JobMatcher
from app.utils.language_analyzer import LanguageAnalyzer
from app.utils.report_generator import ReportGenerator
import os
import time

def analyze_resume(file_path, job_description=None):
    """
    Analyze a resume file and return the results.
    
    Args:
        file_path: Path to the resume file
        job_description: Optional job description text
        
    Returns:
        Dictionary containing analysis results
    """
    start_time = time.time()
    
    # Initialize analyzers
    text_extractor = TextExtractor()
    format_checker = FormatChecker()
    section_detector = SectionDetector()
    job_matcher = JobMatcher()
    language_analyzer = LanguageAnalyzer()
    
    # Extract text
    resume_text, error = text_extractor.extract_text(file_path)
    if error:
        raise Exception(f"Error extracting text: {error}")
    
    # Check formatting
    format_issues = format_checker.check_format(file_path, resume_text)
    
    # Check sections
    section_issues = section_detector.detect_sections(resume_text)
    
    # Check job match
    job_match_score = 0.0
    missing_keywords = []
    if job_description:
        job_match_score, missing_keywords = job_matcher.match_resume(resume_text, job_description)
    
    # Check language
    language_issues = language_analyzer.analyze_language(resume_text)
    
    # Generate recommendations
    recommendations = generate_recommendations(
        format_issues,
        section_issues,
        missing_keywords,
        language_issues
    )
    
    # Calculate processing time
    processing_time = time.time() - start_time
    
    return {
        'ats_score': job_match_score,
        'format_issues': format_issues,
        'section_issues': section_issues,
        'missing_keywords': missing_keywords,
        'language_issues': language_issues,
        'recommendations': recommendations,
        'processing_time': processing_time
    }

def generate_recommendations(format_issues, section_issues, missing_keywords, language_issues):
    """
    Generate actionable recommendations based on analysis results.
    """
    recommendations = []
    
    # Format recommendations
    if format_issues:
        recommendations.append({
            'category': 'formatting',
            'title': 'Improve Resume Formatting',
            'description': 'Your resume contains formatting that may not be ATS-friendly.',
            'suggestions': [
                'Use standard fonts (Arial, Times New Roman)',
                'Avoid tables and columns',
                'Remove headers and footers',
                'Use consistent formatting throughout'
            ]
        })
    
    # Section recommendations
    if section_issues:
        recommendations.append({
            'category': 'sections',
            'title': 'Add Missing Sections',
            'description': 'Your resume is missing some important sections.',
            'suggestions': [f"Add a {issue['section']} section" for issue in section_issues]
        })
    
    # Keyword recommendations
    if missing_keywords:
        recommendations.append({
            'category': 'keywords',
            'title': 'Include Important Keywords',
            'description': 'Your resume is missing some important keywords from the job description.',
            'suggestions': [f"Add keyword: {issue['keyword']}" for issue in missing_keywords]
        })
    
    # Language recommendations
    if language_issues:
        recommendations.append({
            'category': 'language',
            'title': 'Improve Language and Writing Style',
            'description': 'Your resume could benefit from stronger language and writing style.',
            'suggestions': [
                'Use active voice instead of passive voice',
                'Be more specific in your descriptions',
                'Use action verbs to describe achievements',
                'Quantify your accomplishments'
            ]
        })
    
    return recommendations 