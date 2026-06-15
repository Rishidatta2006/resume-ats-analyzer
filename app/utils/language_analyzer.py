import re
from typing import List, Dict
import language_tool_python
import spacy

class LanguageAnalyzer:
    def __init__(self):
        # Initialize language tool for grammar checking
        self.tool = language_tool_python.LanguageTool('en-US')
        
        # Load spaCy model for NLP processing
        self.nlp = spacy.load('en_core_web_sm')
        
        # Action verbs commonly used in resumes
        self.action_verbs = {
            'achieved', 'improved', 'developed', 'managed', 'created', 'implemented',
            'designed', 'led', 'increased', 'reduced', 'negotiated', 'established',
            'supervised', 'coordinated', 'trained', 'mentored', 'analyzed', 'launched',
            'delivered', 'generated', 'streamlined', 'optimized', 'innovated',
            'spearheaded', 'orchestrated', 'executed', 'pioneered', 'transformed'
        }
        
        # Weak words to avoid
        self.weak_words = {
            'helped', 'worked', 'handled', 'responsible', 'participated', 'assisted',
            'tried', 'attempted', 'supported', 'involved', 'did', 'made', 'got',
            'was', 'were', 'am', 'is', 'are'
        }
    
    def analyze_language(self, text: str) -> List[Dict]:
        """
        Analyze resume language and writing style.
        
        Args:
            text: Resume text content
            
        Returns:
            List of language issues found
        """
        issues = []
        
        # Check grammar and spelling
        grammar_issues = self._check_grammar(text)
        if grammar_issues:
            issues.extend(grammar_issues)
        
        # Check passive voice
        passive_issues = self._check_passive_voice(text)
        if passive_issues:
            issues.extend(passive_issues)
        
        # Check action verbs
        verb_issues = self._check_action_verbs(text)
        if verb_issues:
            issues.extend(verb_issues)
        
        # Check bullet point consistency
        bullet_issues = self._check_bullet_points(text)
        if bullet_issues:
            issues.extend(bullet_issues)
        
        # Check tense consistency
        tense_issues = self._check_tense_consistency(text)
        if tense_issues:
            issues.extend(tense_issues)
        
        return issues
    
    def _check_grammar(self, text: str) -> List[Dict]:
        """Check grammar and spelling."""
        issues = []
        matches = self.tool.check(text)
        
        for match in matches:
            if match.ruleId not in ['WHITESPACE_RULE', 'UPPERCASE_SENTENCE_START']:
                issues.append({
                    'type': 'grammar',
                    'message': match.message,
                    'suggestion': match.replacements[0] if match.replacements else None,
                    'context': text[max(0, match.offset-20):match.offset+match.errorLength+20]
                })
        
        return issues
    
    def _check_passive_voice(self, text: str) -> List[Dict]:
        """Check for passive voice usage."""
        issues = []
        doc = self.nlp(text)
        
        for sent in doc.sents:
            if self._is_passive(sent):
                issues.append({
                    'type': 'passive_voice',
                    'message': 'Use active voice instead of passive voice',
                    'context': sent.text
                })
        
        return issues
    
    def _check_action_verbs(self, text: str) -> List[Dict]:
        """Check for weak verbs and missing action verbs."""
        issues = []
        doc = self.nlp(text)
        
        for sent in doc.sents:
            has_action_verb = False
            has_weak_verb = False
            
            for token in sent:
                if token.pos_ == 'VERB':
                    if token.text.lower() in self.action_verbs:
                        has_action_verb = True
                    elif token.text.lower() in self.weak_words:
                        has_weak_verb = True
            
            if has_weak_verb and not has_action_verb:
                issues.append({
                    'type': 'weak_verb',
                    'message': 'Use stronger action verbs',
                    'context': sent.text,
                    'suggestions': list(self.action_verbs)[:5]
                })
        
        return issues
    
    def _check_bullet_points(self, text: str) -> List[Dict]:
        """Check bullet point consistency."""
        issues = []
        lines = text.split('\n')
        bullet_patterns = [r'•', r'-', r'\*', r'·', r'○', r'►', r'▪', r'■']
        
        current_pattern = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            for pattern in bullet_patterns:
                if re.match(f'^\s*{pattern}\s', line):
                    if current_pattern and pattern != current_pattern:
                        issues.append({
                            'type': 'bullet_consistency',
                            'message': 'Use consistent bullet point style',
                            'context': line
                        })
                    current_pattern = pattern
                    break
        
        return issues
    
    def _check_tense_consistency(self, text: str) -> List[Dict]:
        """Check verb tense consistency."""
        issues = []
        doc = self.nlp(text)
        
        current_tense = None
        for sent in doc.sents:
            for token in sent:
                if token.pos_ == 'VERB' and token.tag_ != 'VBG':  # Ignore gerunds
                    tense = self._get_verb_tense(token)
                    if current_tense and tense != current_tense:
                        issues.append({
                            'type': 'tense_consistency',
                            'message': 'Maintain consistent verb tense',
                            'context': sent.text
                        })
                    current_tense = tense
        
        return issues
    
    def _is_passive(self, sent) -> bool:
        """Check if a sentence is in passive voice."""
        for token in sent:
            if token.dep_ == 'nsubjpass' or token.dep_ == 'auxpass':
                return True
        return False
    
    def _get_verb_tense(self, token) -> str:
        """Get the tense of a verb token."""
        if token.tag_ in ['VBD', 'VBN']:
            return 'past'
        elif token.tag_ in ['VBP', 'VBZ']:
            return 'present'
        elif token.tag_ == 'VB':
            return 'base'
        return None 