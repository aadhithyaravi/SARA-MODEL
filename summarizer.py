"""
📝 CONTENT SUMMARIZER - Enhanced with robust text summarization
"""
import re
import logging
from typing import List, Dict, Tuple
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from collections import Counter
import os

# Download NLTK data if not available
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    try:
        nltk.download('punkt', quiet=True)
    except:
        pass

logging.basicConfig(level=logging.INFO)

class ContentSummarizer:
    """
    Enhanced content summarizer with robust text condensation
    """
    
    def __init__(self):
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'can', 'it', 'its', 'they', 'them',
            'their', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she',
            'we', 'us', 'our', 'my', 'your', 'his', 'her'
        }
        
        logging.info("📝 Content Summarizer initialized with enhanced algorithms")
    
    def summarize(self, content: str, original_query: str, max_sentences: int = 4, max_length: int = 400) -> str:
        """
        Enhanced summarization with query relevance and quality control
        """
        if not content or len(content.strip()) < 50:
            logging.warning("📝 Content too short for summarization")
            return content or "No content available for summarization."
        
        try:
            # Step 1: Clean content
            cleaned_content = self._clean_content(content)
            
            # Step 2: Extract meaningful sentences
            sentences = self._extract_quality_sentences(cleaned_content)
            
            if len(sentences) <= max_sentences:
                summary = ' '.join(sentences)
                return self._post_process_summary(summary)
            
            # Step 3: Score sentences based on relevance and importance
            scored_sentences = self._score_sentences(sentences, original_query)
            
            # Step 4: Select top sentences ensuring coherence
            top_sentences = self._select_coherent_sentences(scored_sentences, max_sentences)
            
            # Step 5: Generate final summary
            summary = ' '.join(top_sentences)
            summary = self._ensure_proper_length(summary, max_length)
            summary = self._post_process_summary(summary)
            
            logging.info(f"📝 Summary generated: {len(summary)} characters, {len(top_sentences)} sentences")
            return summary
            
        except Exception as e:
            logging.error(f"❌ Summarization failed: {e}")
            return self._fallback_summary(content, max_sentences, max_length)
    
    def _clean_content(self, content: str) -> str:
        """Enhanced content cleaning"""
        if not content:
            return ""
        
        # Remove HTML tags
        content = re.sub(r'<[^>]+>', '', content)
        
        # Remove URLs
        content = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', content)
        
        # Remove special characters but keep basic punctuation
        content = re.sub(r'[^\w\s.,!?;:()\-]', '', content)
        
        # Remove extra whitespace
        content = re.sub(r'\s+', ' ', content)
        
        # Remove citation markers and references
        content = re.sub(r'\[\d+\]', '', content)
        content = re.sub(r'\(\s*\d+\s*\)', '', content)
        
        # Remove common web junk
        junk_patterns = [
            r'share this article',
            r'read more',
            r'click here',
            r'follow us on',
            r'sign up for',
            r'subscribe to',
            r'related articles',
            r'popular posts',
            r'advertisement',
            r'cookie policy',
            r'privacy policy',
            r'terms of use'
        ]
        
        for pattern in junk_patterns:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE)
        
        return content.strip()
    
    def _extract_quality_sentences(self, content: str) -> List[str]:
        """Extract high-quality sentences from content"""
        try:
            # Use NLTK for sentence tokenization
            sentences = sent_tokenize(content)
            
            # Filter sentences by quality metrics
            quality_sentences = []
            for sentence in sentences:
                sentence = sentence.strip()
                word_count = len(sentence.split())
                
                # Quality filters
                if (8 <= word_count <= 40 and  # Reasonable length
                    not sentence.isupper() and  # Not all caps
                    any(c.isalpha() for c in sentence) and  # Contains letters
                    not self._is_navigation_sentence(sentence)):  # Not navigation
                    quality_sentences.append(sentence)
            
            return quality_sentences if quality_sentences else sentences[:10]  # Fallback
            
        except:
            # Fallback to simple sentence splitting
            sentences = re.split(r'[.!?]+', content)
            return [s.strip() for s in sentences if 20 <= len(s.strip()) <= 500][:10]
    
    def _is_navigation_sentence(self, sentence: str) -> bool:
        """Check if sentence is navigation or boilerplate text"""
        navigation_indicators = [
            'home', 'menu', 'navigation', 'sidebar', 'footer', 'header',
            'login', 'sign up', 'subscribe', 'follow us', 'share this',
            'copyright', 'all rights reserved', 'privacy policy'
        ]
        
        sentence_lower = sentence.lower()
        return any(indicator in sentence_lower for indicator in navigation_indicators)
    
    def _score_sentences(self, sentences: List[str], query: str) -> List[Tuple[str, float]]:
        """Score sentences based on relevance to query and importance"""
        query_words = set(word_tokenize(query.lower()))
        query_words = query_words - self.stop_words
        
        scored_sentences = []
        
        for i, sentence in enumerate(sentences):
            if len(sentence.split()) < 5:  # Skip very short sentences
                continue
                
            score = self._calculate_sentence_score(sentence, query_words, i, len(sentences))
            scored_sentences.append((sentence, score))
        
        return scored_sentences
    
    def _calculate_sentence_score(self, sentence: str, query_words: set, position: int, total_sentences: int) -> float:
        """Calculate comprehensive score for a sentence"""
        sentence_words = set(word_tokenize(sentence.lower()))
        sentence_words = sentence_words - self.stop_words
        
        if not sentence_words:
            return 0.0
        
        # 1. Word overlap with query (40% weight)
        overlap = len(query_words.intersection(sentence_words))
        word_score = (overlap / len(query_words)) * 0.4 if query_words else 0
        
        # 2. Position score (15% weight) - earlier and later sentences often important
        if position == 0:  # First sentence
            position_score = 0.15
        elif position == total_sentences - 1:  # Last sentence
            position_score = 0.12
        elif position < 3:  # Early sentences
            position_score = 0.1
        else:
            position_score = 0.05
        
        # 3. Length score (15% weight) - medium-length sentences preferred
        word_count = len(sentence.split())
        if 12 <= word_count <= 25:
            length_score = 0.15
        elif 8 <= word_count <= 35:
            length_score = 0.1
        else:
            length_score = 0.05
        
        # 4. Keyword density (15% weight)
        keyword_density = overlap / len(sentence_words) if sentence_words else 0
        density_score = min(keyword_density * 1.5, 0.15)
        
        # 5. Content quality (15% weight)
        quality_score = self._assess_sentence_quality(sentence) * 0.15
        
        total_score = word_score + position_score + length_score + density_score + quality_score
        return min(total_score, 1.0)
    
    def _assess_sentence_quality(self, sentence: str) -> float:
        """Assess the quality of a sentence"""
        words = sentence.split()
        
        # Penalize sentences with too many stop words
        stop_word_count = sum(1 for word in words if word.lower() in self.stop_words)
        stop_word_ratio = stop_word_count / len(words) if words else 1
        
        # Reward sentences with proper nouns and specific terms
        specific_terms = sum(1 for word in words if len(word) > 5 and word[0].isupper())
        specific_ratio = specific_terms / len(words) if words else 0
        
        quality = (1 - stop_word_ratio) + specific_ratio
        return min(quality / 2, 1.0)  # Normalize to 0-1
    
    def _select_coherent_sentences(self, scored_sentences: List[Tuple[str, float]], max_sentences: int) -> List[str]:
        """Select sentences ensuring temporal coherence"""
        if not scored_sentences:
            return []
        
        # Sort by score descending
        scored_sentences.sort(key=lambda x: x[1], reverse=True)
        
        # Take top sentences but maintain some order
        top_scored = scored_sentences[:max_sentences * 2]  # Get more for selection
        all_sentences = [sentence for sentence, score in scored_sentences]
        
        # Select sentences trying to maintain some original order
        selected = []
        for sentence, score in top_scored:
            if sentence in all_sentences and len(selected) < max_sentences:
                selected.append(sentence)
        
        # Sort selected sentences by original position for coherence
        selected_sorted = [s for s in all_sentences if s in selected][:max_sentences]
        
        return selected_sorted
    
    def _ensure_proper_length(self, summary: str, max_length: int) -> str:
        """Ensure summary doesn't exceed maximum length"""
        if len(summary) <= max_length:
            return summary
        
        # Truncate but try to end at sentence boundary
        sentences = re.split(r'([.!?])', summary)
        truncated = ""
        
        for i in range(0, len(sentences)-1, 2):
            if i + 1 < len(sentences):
                potential_addition = sentences[i] + sentences[i+1]
                if len(truncated + potential_addition) <= max_length:
                    truncated += potential_addition
                else:
                    break
        
        return truncated.strip() or summary[:max_length-3] + '...'
    
    def _post_process_summary(self, summary: str) -> str:
        """Post-process summary for better readability"""
        if not summary:
            return "Unable to generate summary from the available content."
        
        # Ensure proper capitalization
        sentences = re.split(r'([.!?]+\s*)', summary)
        processed_sentences = []
        
        for i, part in enumerate(sentences):
            if i % 2 == 0:  # Sentence content
                part = part.strip()
                if part and part[0].islower():
                    part = part[0].upper() + part[1:]
                processed_sentences.append(part)
            else:  # Punctuation
                processed_sentences.append(part)
        
        summary = ''.join(processed_sentences)
        
        # Remove excessive whitespace
        summary = re.sub(r'\s+', ' ', summary).strip()
        
        # Ensure it ends with proper punctuation
        if summary and summary[-1] not in '.!?':
            summary += '.'
        
        return summary
    
    def _fallback_summary(self, content: str, max_sentences: int, max_length: int) -> str:
        """Robust fallback summarization method"""
        try:
            # Simple approach: extract key sentences
            sentences = re.split(r'[.!?]+', content)
            sentences = [s.strip() for s in sentences if 30 <= len(s.strip()) <= 400]
            
            if not sentences:
                return "The content appears to be too brief or unstructured for meaningful summarization."
            
            if len(sentences) <= max_sentences:
                summary = '. '.join(sentences) + '.'
                return self._post_process_summary(summary)
            
            # Take first, middle, and last sentences for diversity
            selected = []
            if sentences:
                selected.append(sentences[0])  # First sentence
            if len(sentences) > 2:
                selected.append(sentences[len(sentences)//2])  # Middle sentence
            if len(sentences) > 1:
                selected.append(sentences[-1])  # Last sentence
            
            # Add more sentences if needed
            for sentence in sentences:
                if sentence not in selected and len(selected) < max_sentences:
                    selected.append(sentence)
            
            summary = '. '.join(selected) + '.'
            summary = self._ensure_proper_length(summary, max_length)
            
            return self._post_process_summary(summary)
            
        except Exception as e:
            logging.error(f"❌ Fallback summarization failed: {e}")
            return "I encountered difficulties processing the available information. The content may be too complex or unstructured for effective summarization."
    
    def get_summary_stats(self, content: str, summary: str) -> Dict:
        """Get statistics about summarization process"""
        original_words = len(content.split()) if content else 0
        summary_words = len(summary.split()) if summary else 0
        
        compression_ratio = 1 - (summary_words / original_words) if original_words > 0 else 0
        
        return {
            "original_word_count": original_words,
            "summary_word_count": summary_words,
            "compression_ratio": round(compression_ratio, 2),
            "summary_quality": "good" if summary_words >= 15 and compression_ratio > 0.3 else "fair"
        }