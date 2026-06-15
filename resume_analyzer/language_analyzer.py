import re
from typing import List, Dict, Any

class LanguageAnalyzer:
    def __init__(self):
        self.tool = None
        try:
            import language_tool_python
            self.tool = language_tool_python.LanguageTool('en-US')
        except Exception as e:
            print(f"Warning: Could not initialize LanguageTool. Grammar checking will be limited. Error: {str(e)}")
        
        self.passive_voice_patterns = [
            r'\b(was|were)\s+\w+ed\b',
            r'\b(has|have)\s+been\s+\w+ed\b',
            r'\b(had)\s+been\s+\w+ed\b',
            r'\b(is|are)\s+\w+ed\b'
        ]
        self.weak_words = [
            'assisted', 'helped', 'participated', 'involved',
            'responsible for', 'duties included', 'hardworking',
            'good', 'excellent', 'strong', 'great'
        ]
    
    def analyze_language(self, text: str) -> List[Dict[str, Any]]:
        """
        Analyze language in the resume for passive voice and weak terms.
        
        Args:
            text: Extracted text from the resume
            
        Returns:
            List of language issues found
        """
        issues = []
        
        # Check for passive voice
        passive_issues = self._check_passive_voice(text)
        issues.extend(passive_issues)
        
        # Check for weak language
        weak_language_issues = self._check_weak_language(text)
        issues.extend(weak_language_issues)
        
        # Check for grammar and spelling if LanguageTool is available
        if self.tool:
            grammar_issues = self._check_grammar(text)
            issues.extend(grammar_issues)
        
        return issues
    
    def _check_passive_voice(self, text: str) -> List[Dict[str, Any]]:
        """Check for passive voice constructions."""
        issues = []
        for pattern in self.passive_voice_patterns:
            matches = re.finditer(pattern, text.lower())
            for match in matches:
                issues.append({
                    'type': 'passive_voice',
                    'message': f'Uses passive voice: "{match.group()}"',
                    'suggestion': 'Consider using active voice (e.g., "led" instead of "was led")',
                    'severity': 'medium'
                })
        return issues
    
    def _check_weak_language(self, text: str) -> List[Dict[str, Any]]:
        """Check for weak or vague language."""
        issues = []
        text_lower = text.lower()
        for word in self.weak_words:
            if word in text_lower:
                issues.append({
                    'type': 'weak_language',
                    'message': f'Uses weak language: "{word}"',
                    'suggestion': 'Use more specific and impactful language',
                    'severity': 'low'
                })
        return issues
    
    def _check_grammar(self, text: str) -> List[Dict[str, Any]]:
        """Check for grammar and spelling errors."""
        if not self.tool:
            return []
            
        issues = []
        matches = self.tool.check(text)
        for match in matches:
            if match.ruleId not in ['UPPERCASE_SENTENCE_START', 'COMMA_PARENTHESIS_WHITESPACE']:
                issues.append({
                    'type': 'grammar',
                    'message': f'Grammar/spelling issue: {match.message}',
                    'suggestion': match.replacements[0] if match.replacements else None,
                    'severity': 'low'
                })
        return issues 