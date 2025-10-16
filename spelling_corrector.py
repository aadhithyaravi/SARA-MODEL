"""
🔤 ADVANCED SPELLING CORRECTOR - Enhanced with better tech term recognition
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
    Enhanced spelling correction with better tech term protection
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
            'netwok': 'network', 'deep': 'deep', 'ai': 'ai',
            'patron': 'python'  # FIX: Prevent python -> patron
        }
        
        # Enhanced tech terms with protection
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
            'tensorflow', 'pytorch', 'keras', 'scikit', 'opencv',
            'python'  # Explicitly protect 'python'
        }
        
        # Protected words that should never be corrected
        self.protected_words = {
            'python', 'java', 'c++', 'html', 'css', 'sql', 'ai', 'api',
            'json', 'xml', 'http', 'https', 'gpt', 'bert', 'cnn', 'rnn'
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
        
        logging.info("🔤 Enhanced Spelling Corrector initialized")
    
    def correct_text(self, text: str) -> str:
        """
        Enhanced spelling correction with protected term preservation
        """
        if not text or len(text.strip()) < 2:
            return text
        
        original_text = text
        
        # Step 0: Extract and protect technical terms before correction
        protected_terms = self._extract_protected_terms(text)
        
        # Step 1: Quick common typo fixes
        text = self._fix_common_typos(text)
        
        # Step 2: Advanced correction with context
        corrected_words = []
        words = text.split()
        
        for i, word in enumerate(words):
            # Check if word is protected
            clean_word = word.strip(string.punctuation).lower()
            if clean_word in self.protected_words:
                corrected_words.append(word)  # Keep original
                continue
                
            corrected_word = self._correct_word_with_context(word, words, i)
            corrected_words.append(corrected_word)
        
        corrected_text = ' '.join(corrected_words)
        
        # Step 3: Grammar correction (skip if mostly protected terms)
        if not self._is_mostly_technical(text):
            corrected_text = self._fix_grammar(corrected_text)
        
        # Step 4: Restore protected terms
        corrected_text = self._restore_protected_terms(corrected_text, protected_terms)
        
        # Step 5: Capitalization and punctuation
        corrected_text = self._fix_capitalization(corrected_text)
        
        if corrected_text != original_text:
            logging.info(f"🔤 Corrected: '{original_text}' -> '{corrected_text}'")
        
        return corrected_text
    
    def _extract_protected_terms(self, text: str) -> Dict[str, str]:
        """Extract and mark protected terms"""
        protected = {}
        words = text.split()
        
        for word in words:
            clean_word = word.strip(string.punctuation).lower()
            if clean_word in self.protected_words:
                protected[clean_word] = word  # Store original casing
        
        return protected
    
    def _restore_protected_terms(self, text: str, protected_terms: Dict[str, str]) -> str:
        """Restore protected terms to their original form"""
        words = text.split()
        restored_words = []
        
        for word in words:
            clean_word = word.strip(string.punctuation).lower()
            if clean_word in protected_terms:
                # Replace with original protected term
                original = protected_terms[clean_word]
                # Preserve any punctuation from corrected version
                if word != clean_word:
                    # Transfer punctuation from corrected to original
                    prefix = word[:len(word) - len(clean_word)] if word.startswith(clean_word) else ''
                    suffix = word[len(clean_word):] if word.endswith(clean_word) else ''
                    restored = prefix + original + suffix
                else:
                    restored = original
                restored_words.append(restored)
            else:
                restored_words.append(word)
        
        return ' '.join(restored_words)
    
    def _is_mostly_technical(self, text: str) -> bool:
        """Check if text contains mostly technical terms"""
        words = text.lower().split()
        if not words:
            return False
        
        tech_word_count = sum(1 for word in words if word.strip(string.punctuation) in self.tech_terms)
        return tech_word_count / len(words) > 0.3
    
    def _fix_common_typos(self, text: str) -> str:
        """Fix common typos using predefined dictionary"""
        words = text.split()
        corrected_words = []
        
        for word in words:
            # Remove punctuation for checking
            clean_word = word.strip(string.punctuation).lower()
            
            if clean_word in self.common_typos and clean_word not in self.protected_words:
                corrected_word = self.common_typos[clean_word]
                # Preserve original punctuation
                if word != clean_word:
                    corrected_word = word.replace(clean_word, corrected_word)
                corrected_words.append(corrected_word)
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)
    
    def _correct_word_with_context(self, word: str, all_words: List[str], position: int) -> str:
        """Enhanced word correction with better protection"""
        clean_word = word.strip(string.punctuation)
        
        # Skip very short words, numbers, or protected terms
        if (len(clean_word) <= 2 or clean_word.isdigit() or 
            clean_word.lower() in self.protected_words):
            return word
        
        # Use TextBlob for general spelling correction
        try:
            blob = TextBlob(clean_word)
            corrected = str(blob.correct())
            
            # Only accept correction if it's significantly different and makes sense
            if (corrected != clean_word and 
                self._is_valid_correction(clean_word, corrected, all_words, position)):
                return word.replace(clean_word, corrected)
        except Exception as e:
            logging.debug(f"TextBlob correction failed for '{word}': {e}")
        
        return word
    
    def _is_valid_correction(self, original: str, corrected: str, all_words: List[str], position: int) -> bool:
        """Enhanced validation for corrections"""
        # Don't correct very short words
        if len(original) <= 2:
            return False
        
        # Never correct protected terms
        if original.lower() in self.protected_words or corrected.lower() in self.protected_words:
            return False
        
        # Check if correction follows context patterns
        if position > 0:
            prev_word = all_words[position-1].strip(string.punctuation).lower()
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
        except Exception as e:
            logging.debug(f"Grammar correction failed: {e}")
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