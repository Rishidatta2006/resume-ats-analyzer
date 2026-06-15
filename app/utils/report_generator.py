from typing import Dict, List
import json
import os
from datetime import datetime

class ReportGenerator:
    def __init__(self):
        self.report_templates = {
            'summary': """# Resume Analysis Report
Generated on: {date}

## Overall Score: {score}/100

### Key Findings
{key_findings}

### Recommendations
{recommendations}
""",
            'section': """
## {section_title}
{section_content}
""",
            'issue': "- {message}\n",
            'recommendation': "- {recommendation}\n"
        }
    
    def generate_report(self, analysis_results: Dict) -> Dict:
        """
        Generate a comprehensive analysis report.
        
        Args:
            analysis_results: Dictionary containing analysis results
            
        Returns:
            Dictionary containing report in different formats
        """
        # Calculate overall score
        score = self._calculate_score(analysis_results)
        
        # Generate key findings
        key_findings = self._generate_key_findings(analysis_results)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(analysis_results)
        
        # Generate report in different formats
        markdown_report = self._generate_markdown(score, key_findings, recommendations)
        json_report = self._generate_json(score, key_findings, recommendations)
        
        return {
            'score': score,
            'markdown': markdown_report,
            'json': json_report,
            'key_findings': key_findings,
            'recommendations': recommendations
        }
    
    def _calculate_score(self, results: Dict) -> int:
        """Calculate overall ATS compatibility score."""
        score = 100
        deductions = {
            'format_issues': 5,      # -5 points per formatting issue
            'section_issues': 10,     # -10 points per missing/incomplete section
            'language_issues': 3,     # -3 points per language issue
            'missing_keywords': 2     # -2 points per missing keyword
        }
        
        # Apply deductions
        for issue_type, penalty in deductions.items():
            if issue_type in results and results[issue_type]:
                score -= len(results[issue_type]) * penalty
        
        # Add job match score if available
        if 'ats_score' in results:
            score = (score + (results['ats_score'] * 100)) / 2
        
        return max(0, min(100, round(score)))
    
    def _generate_key_findings(self, results: Dict) -> List[str]:
        """Generate list of key findings from analysis results."""
        findings = []
        
        # Format issues
        if results.get('format_issues'):
            findings.append(f"Found {len(results['format_issues'])} formatting issues that may affect ATS compatibility")
        
        # Section issues
        if results.get('section_issues'):
            findings.append(f"Missing {len(results['section_issues'])} important resume sections")
        
        # Language issues
        if results.get('language_issues'):
            findings.append(f"Identified {len(results['language_issues'])} language improvement opportunities")
        
        # Keyword matches
        if results.get('missing_keywords'):
            findings.append(f"Missing {len(results['missing_keywords'])} important keywords from job description")
        
        # ATS score
        if 'ats_score' in results:
            score = results['ats_score'] * 100
            findings.append(f"Resume matches {score:.1f}% of job requirements")
        
        return findings
    
    def _generate_recommendations(self, results: Dict) -> List[Dict]:
        """Generate prioritized recommendations from analysis results."""
        recommendations = []
        
        # High priority recommendations
        if results.get('section_issues'):
            recommendations.append({
                'priority': 'high',
                'category': 'structure',
                'message': 'Add missing sections to your resume',
                'details': [f"Add {issue['section']} section" for issue in results['section_issues']]
            })
        
        if results.get('format_issues'):
            recommendations.append({
                'priority': 'high',
                'category': 'formatting',
                'message': 'Fix formatting issues for better ATS compatibility',
                'details': [issue['message'] for issue in results['format_issues']]
            })
        
        # Medium priority recommendations
        if results.get('missing_keywords'):
            high_priority_keywords = [kw['keyword'] for kw in results['missing_keywords'] 
                                   if kw['importance'] == 'high']
            if high_priority_keywords:
                recommendations.append({
                    'priority': 'medium',
                    'category': 'keywords',
                    'message': 'Include important keywords from job description',
                    'details': [f"Add keyword: {kw}" for kw in high_priority_keywords]
                })
        
        # Lower priority recommendations
        if results.get('language_issues'):
            recommendations.append({
                'priority': 'low',
                'category': 'language',
                'message': 'Improve language and writing style',
                'details': [issue['message'] for issue in results['language_issues']]
            })
        
        return recommendations
    
    def _generate_markdown(self, score: int, findings: List[str], recommendations: List[Dict]) -> str:
        """Generate markdown format report."""
        # Format date
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Format key findings
        findings_text = "\n".join(f"- {finding}" for finding in findings)
        
        # Format recommendations
        recommendations_text = ""
        for priority in ['high', 'medium', 'low']:
            priority_recs = [r for r in recommendations if r['priority'] == priority]
            if priority_recs:
                recommendations_text += f"\n### {priority.title()} Priority:\n"
                for rec in priority_recs:
                    recommendations_text += f"- {rec['message']}\n"
                    for detail in rec['details']:
                        recommendations_text += f"  - {detail}\n"
        
        # Generate report using template
        return self.report_templates['summary'].format(
            date=date,
            score=score,
            key_findings=findings_text,
            recommendations=recommendations_text
        )
    
    def _generate_json(self, score: int, findings: List[str], recommendations: List[Dict]) -> str:
        """Generate JSON format report."""
        report = {
            'generated_at': datetime.now().isoformat(),
            'score': score,
            'key_findings': findings,
            'recommendations': recommendations
        }
        return json.dumps(report, indent=2) 