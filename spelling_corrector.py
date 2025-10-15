"""
🔤 ADVANCED SPELLING CORRECTOR - Handles misspellings and grammatical errors
"""
import re
import logging
from typing import List, Tuple, Dict
from textblob import TextBlob
import nltk
from nltk.corpus import wordnet
import string

# Download required NLTK data
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

logging.basicConfig(level=logging.INFO)

class AdvancedSpellingCorrector:
    """
    Advanced spelling correction with context awareness
    """
    
    def __init__(self):
        self.common_typos = {
            'wat': 'what', 'wht': 'what', 'whn': 'when', 'wer': 'where',
            'hw': 'how', 'wy': 'why', 'wch': 'which', 'teh': 'the',
            'thn': 'then', 'thr': 'there', 'tht': 'that', 'bt': 'but',
            'bcoz': 'because', 'bcuz': 'because', 'cuz': 'because',
            'plz': 'please', 'pls': 'please', 'u': 'you', 'ur': 'your',
            'r': 'are', 'dont': "don't", 'wont': "won't", 'cant': "can't",
            'shud': 'should', 'wud': 'would', 'cud': 'could',
            'diffrence': 'difference', 'differnce': 'difference',
            'expln': 'explain', 'defne': 'define', 'descibe': 'describe',
            'compar': 'compare', 'compair': 'compare',
            'pythn': 'python', 'javascrpt': 'javascript', 'c++': 'c++',
            'progrm': 'program', 'algorith': 'algorithm', 'functon': 'function',
            'variabl': 'variable', 'strng': 'string', 'intger': 'integer',
            'boolen': 'boolean', 'arry': 'array', 'lst': 'list',
            'dictionry': 'dictionary', 'syntax': 'syntax', 'semantc': 'semantic',
            'compile': 'compile', 'execute': 'execute', 'runn': 'run',
            'eror': 'error', 'exeption': 'exception', 'debug': 'debug',
            'macheen': 'machine', 'lernng': 'learning', 'neural': 'neural',
            'netwok': 'network', 'deep': 'deep', 'ai': 'ai'
        }
        
        self.tech_terms = {
            'python', 'java', 'javascript', 'html', 'css', 'react', 'node',
            'database', 'sql', 'nosql', 'mongodb', 'mysql', 'postgresql',
            'algorithm', 'data structure', 'array', 'list', 'stack', 'queue',
            'tree', 'graph', 'hash', 'sort', 'search', 'recursion',
            'oop', 'object', 'class', 'inheritance', 'polymorphism',
            'encapsulation', 'abstraction', 'interface', 'method',
            'function', 'variable', 'constant', 'loop', 'conditional',
            'api', 'rest', 'json', 'xml', 'http', 'https',
            'machine learning', 'deep learning', 'neural network',
            'cnn', 'rnn', 'lstm', 'transformer', 'gpt', 'bert',
            'computer vision', 'nlp', 'natural language processing',
            'data science', 'analytics', 'visualization', 'pandas', 'numpy',
            'tensorflow', 'pytorch', 'keras', 'scikit', 'opencv'
        }
        
        self.context_patterns = {
            'what': ['is', 'are', 'does', 'do', 'can', 'should', 'would', 'could'],
            'how': ['to', 'do', 'does', 'can', 'should', 'would', 'could'],
            'why': ['is', 'are', 'does', 'do', 'can', 'should', 'would', 'could'],
            'when': ['is', 'are', 'does', 'do', 'can', 'should', 'would', 'could'],
            'where': ['is', 'are', 'does', 'do', 'can', 'should', 'would', 'could'],
            'explain': ['the', 'this', 'that', 'these', 'those'],
            'define': ['the', 'this', 'that', 'these', 'those'],
            'compare': ['and', 'with', 'to', 'between']
        }
        
        logging.info("🔤 Advanced Spelling Corrector initialized")
    
    def correct_text(self, text: str) -> str:
        """
        Correct spelling and grammar with context awareness
        """
        if not text or len(text.strip()) < 2:
            return text
        
        original_text = text
        text = text.lower().strip()
        
        # Step 1: Quick common typo fixes
        text = self._fix_common_typos(text)
        
        # Step 2: Advanced correction with context
        corrected_words = []
        words = text.split()
        
        for i, word in enumerate(words):
            corrected_word = self._correct_word_with_context(word, words, i)
            corrected_words.append(corrected_word)
        
        corrected_text = ' '.join(corrected_words)
        
        # Step 3: Grammar correction
        corrected_text = self._fix_grammar(corrected_text)
        
        # Step 4: Capitalization and punctuation
        corrected_text = self._fix_capitalization(corrected_text)
        
        if corrected_text != original_text:
            logging.info(f"🔤 Corrected: '{original_text}' -> '{corrected_text}'")
        
        return corrected_text
    
    def _fix_common_typos(self, text: str) -> str:
        """Fix common typos using predefined dictionary"""
        words = text.split()
        corrected_words = []
        
        for word in words:
            # Remove punctuation for checking
            clean_word = word.strip(string.punctuation)
            
            if clean_word in self.common_typos:
                corrected_word = self.common_typos[clean_word]
                # Preserve original punctuation
                if word != clean_word:
                    corrected_word = word.replace(clean_word, corrected_word)
                corrected_words.append(corrected_word)
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)
    
    def _correct_word_with_context(self, word: str, all_words: List[str], position: int) -> str:
        """Correct word with context awareness"""
        clean_word = word.strip(string.punctuation)
        
        # Skip very short words or numbers
        if len(clean_word) <= 2 or clean_word.isdigit():
            return word
        
        # Check if it's a tech term that might be misspelled
        if self._is_likely_tech_term(clean_word, all_words, position):
            corrected = self._correct_tech_term(clean_word)
            if corrected != clean_word:
                return word.replace(clean_word, corrected)
        
        # Use TextBlob for general spelling correction
        blob = TextBlob(clean_word)
        corrected = str(blob.correct())
        
        # Only accept correction if it's significantly different and makes sense
        if (corrected != clean_word and 
            self._is_valid_correction(clean_word, corrected, all_words, position)):
            return word.replace(clean_word, corrected)
        
        return word
    
    def _is_likely_tech_term(self, word: str, all_words: List[str], position: int) -> bool:
        """Check if word is likely a tech term based on context"""
        # Check previous words for tech context
        tech_indicators = {'code', 'program', 'algorithm', 'data', 'function', 
                          'class', 'object', 'variable', 'method', 'api'}
        
        if position > 0:
            prev_word = all_words[position-1].strip(string.punctuation)
            if prev_word in tech_indicators:
                return True
        
        # Check if word resembles known tech terms
        for tech_term in self.tech_terms:
            if (self._calculate_similarity(word, tech_term) > 0.7 or
                tech_term.startswith(word) or
                word in tech_term):
                return True
        
        return False
    
    def _correct_tech_term(self, word: str) -> str:
        """Correct tech terms using similarity matching"""
        best_match = word
        best_similarity = 0
        
        for tech_term in self.tech_terms:
            similarity = self._calculate_similarity(word, tech_term)
            if similarity > best_similarity and similarity > 0.6:
                best_similarity = similarity
                best_match = tech_term
        
        return best_match
    
    def _calculate_similarity(self, word1: str, word2: str) -> float:
        """Calculate similarity between two words"""
        set1 = set(word1)
        set2 = set(word2)
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0
    
    def _is_valid_correction(self, original: str, corrected: str, all_words: List[str], position: int) -> bool:
        """Check if correction is valid in context"""
        # Don't correct very short words
        if len(original) <= 2:
            return False
        
        # Check if correction follows context patterns
        if position > 0:
            prev_word = all_words[position-1].strip(string.punctuation)
            if (prev_word in self.context_patterns and 
                corrected not in self.context_patterns[prev_word]):
                return False
        
        # Check if correction is a real word
        if not wordnet.synsets(corrected):
            return False
        
        return True
    
    def _fix_grammar(self, text: str) -> str:
        """Fix basic grammar issues"""
        try:
            blob = TextBlob(text)
            corrected = str(blob.correct())
            return corrected
        except:
            return text
    
    def _fix_capitalization(self, text: str) -> str:
        """Fix capitalization and punctuation"""
        if not text:
            return text
        
        # Capitalize first letter
        text = text[0].upper() + text[1:] if text else text
        
        # Ensure it ends with punctuation
        if text and text[-1] not in '.!?':
            text += '.'
        
        return text
    
    def get_correction_stats(self, original: str, corrected: str) -> Dict:
        """Get statistics about correction"""
        original_words = original.split()
        corrected_words = corrected.split()
        
        changes = 0
        for orig, corr in zip(original_words, corrected_words):
            if orig != corr:
                changes += 1
        
        return {
            "original_length": len(original),
            "corrected_length": len(corrected),
            "words_changed": changes,
            "change_percentage": round((changes / len(original_words)) * 100, 2) if original_words else 0
        }