from typing import List, Dict, Any
import json

class ReportGenerator:
    def __init__(self):
        self.severity_colors = {
            'high': '🔴',
            'medium': '🟡',
            'low': '🟢',
            'error': '⚫'
        }
    
    def generate_report(self, 
                       format_issues: List[Dict[str, Any]],
                       section_issues: List[Dict[str, Any]],
                       job_match_score: float,
                       missing_keywords: List[Dict[str, Any]],
                       language_issues: List[Dict[str, Any]]) -> str:
        """
        Generate a comprehensive feedback report.
        
        Args:
            format_issues: List of formatting issues
            section_issues: List of missing sections
            job_match_score: Similarity score with job description
            missing_keywords: List of missing keywords
            language_issues: List of language issues
            
        Returns:
            Formatted report string
        """
        report = []
        
        # Add header
        report.append("# Resume Analysis Report\n")
        
        # Add ATS compatibility score
        report.append(f"## ATS Compatibility Score: {job_match_score:.0%}\n")
        
        # Add formatting issues
        if format_issues:
            report.append("## Formatting Issues\n")
            for issue in format_issues:
                report.append(self._format_issue(issue))
        
        # Add section issues
        if section_issues:
            report.append("## Missing Sections\n")
            for issue in section_issues:
                report.append(self._format_issue(issue))
        
        # Add job match issues
        if missing_keywords:
            report.append("## Job Description Match\n")
            report.append(f"Missing keywords from job description:\n")
            for issue in missing_keywords:
                report.append(self._format_issue(issue))
        
        # Add language issues
        if language_issues:
            report.append("## Language and Writing Style\n")
            for issue in language_issues:
                report.append(self._format_issue(issue))
        
        # Add summary
        report.append("\n## Summary")
        total_issues = len(format_issues) + len(section_issues) + len(missing_keywords) + len(language_issues)
        report.append(f"Total issues found: {total_issues}")
        
        return "\n".join(report)
    
    def _format_issue(self, issue: Dict[str, Any]) -> str:
        """Format a single issue for the report."""
        severity_icon = self.severity_colors.get(issue.get('severity', 'low'), '⚪')
        message = f"{severity_icon} {issue['message']}"
        
        if 'suggestion' in issue and issue['suggestion']:
            message += f"\n   💡 Suggestion: {issue['suggestion']}"
        
        return message
    
    def save_report(self, report: str, output_path: str):
        """Save the report to a file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
    
    def save_issues_json(self, 
                        format_issues: List[Dict[str, Any]],
                        section_issues: List[Dict[str, Any]],
                        job_match_score: float,
                        missing_keywords: List[Dict[str, Any]],
                        language_issues: List[Dict[str, Any]],
                        output_path: str):
        """Save all issues in JSON format for further analysis."""
        data = {
            'format_issues': format_issues,
            'section_issues': section_issues,
            'job_match_score': job_match_score,
            'missing_keywords': missing_keywords,
            'language_issues': language_issues
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2) 