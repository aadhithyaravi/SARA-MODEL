"""
🎓 SELF-LEARNING TRAINER - Enhanced with robust knowledge management
"""
import json
import logging
import re
from typing import Dict, List, Tuple
from collections import defaultdict, Counter
from datetime import datetime
import os

logging.basicConfig(level=logging.INFO)

class ModelTrainer:
    """
    Enhanced trainer with robust knowledge management and learning capabilities
    """
    
    def __init__(self, learnings_path: str = "data/learnings.json"):
        self.learnings_path = learnings_path
        self.learning_data = defaultdict(list)
        self.response_patterns = []
        self.word_associations = defaultdict(list)
        
        self.performance_metrics = {
            "training_examples": 0,
            "successful_learns": 0,
            "failed_learns": 0,
            "reinforcement_updates": 0
        }
        
        self._load_learnings()
        logging.info("🎓 Enhanced Model Trainer initialized")
    
    def _load_learnings(self):
        """Load existing learning data"""
        try:
            if os.path.exists(self.learnings_path):
                with open(self.learnings_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.learning_data = defaultdict(list, data.get("learning_data", {}))
                    self.response_patterns = data.get("response_patterns", [])
                    self.word_associations = defaultdict(list, data.get("word_associations", {}))
                    self.performance_metrics = data.get("performance_metrics", self.performance_metrics)
                logging.info(f"📚 Loaded {len(self.learning_data)} learning examples")
        except Exception as e:
            logging.error(f"❌ Failed to load learnings: {e}")
    
    def _save_learnings(self):
        """Save learning data to file"""
        try:
            os.makedirs(os.path.dirname(self.learnings_path), exist_ok=True)
            data = {
                "learning_data": dict(self.learning_data),
                "response_patterns": self.response_patterns,
                "word_associations": dict(self.word_associations),
                "performance_metrics": self.performance_metrics,
                "last_updated": datetime.now().isoformat()
            }
            with open(self.learnings_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f"❌ Failed to save learnings: {e}")
    
    def update_with_example(self, query: str, response: str, context: str = None):
        """
        Enhanced learning from successful interactions
        """
        try:
            query_key = self._normalize_query(query)
            
            learning_example = {
                "query": query_key,
                "response": response,
                "context": context,
                "timestamp": datetime.now().isoformat(),
                "source": "interaction",
                "quality_score": self._assess_response_quality(response)
            }
            
            # Store learning example
            self.learning_data[query_key].append(learning_example)
            
            # Extract and learn response patterns
            self._learn_response_patterns(response)
            
            # Update word associations
            self._update_word_associations(query, response)
            
            # Update performance metrics
            self.performance_metrics["training_examples"] += 1
            self.performance_metrics["successful_learns"] += 1
            
            # Save learnings
            self._save_learnings()
            
            logging.info(f"📚 Learned from interaction: '{query_key}' (quality: {learning_example['quality_score']})")
            
        except Exception as e:
            logging.error(f"❌ Learning update failed: {e}")
            self.performance_metrics["failed_learns"] += 1
    
    def _normalize_query(self, query: str) -> str:
        """Normalize query for consistent storage"""
        return ' '.join(query.lower().split()).strip()
    
    def _assess_response_quality(self, response: str) -> float:
        """Assess the quality of a response"""
        if not response:
            return 0.0
        
        quality_indicators = {
            "length_appropriate": 0.3 if 50 <= len(response) <= 500 else 0.1,
            "has_proper_punctuation": 0.2 if any(p in response for p in '.!?') else 0,
            "varied_vocabulary": 0.2 if len(set(response.lower().split())) > 5 else 0.1,
            "informative_content": 0.3 if any(word in response.lower() for word in ['is', 'are', 'can', 'have', 'include', 'involve']) else 0.1
        }
        
        return min(sum(quality_indicators.values()), 1.0)
    
    def _learn_response_patterns(self, response: str):
        """Learn patterns from high-quality responses"""
        try:
            # Only learn from substantial responses
            if len(response) < 30 or len(response.split()) < 5:
                return
            
            # Extract sentence patterns
            sentences = re.split(r'[.!?]+', response)
            
            for sentence in sentences:
                sentence = sentence.strip()
                if 20 <= len(sentence) <= 200:  # Substantial sentences only
                    # Create pattern by replacing specific content
                    pattern = self._create_learnable_pattern(sentence)
                    
                    if pattern and pattern not in self.response_patterns:
                        self.response_patterns.append(pattern)
                        logging.debug(f"🎨 Learned new pattern: {pattern}")
                        
        except Exception as e:
            logging.error(f"❌ Pattern learning failed: {e}")
    
    def _create_learnable_pattern(self, sentence: str) -> str:
        """Create reusable pattern from sentence"""
        words = sentence.split()
        
        if len(words) < 4:
            return sentence
        
        # Identify potential content words to replace with placeholders
        pattern_words = []
        for word in words:
            # Simple heuristic: longer, lowercase words are more likely to be content words
            if len(word) > 5 and word.islower():
                if len(pattern_words) > 0 and pattern_words[-1] == "{topic}":
                    # Avoid consecutive placeholders
                    pattern_words.append(word)
                else:
                    # Replace with placeholder based on context
                    pattern_words.append("{topic}")
            else:
                pattern_words.append(word)
        
        pattern = ' '.join(pattern_words)
        
        # Only keep patterns that have placeholders and are not too generic
        if "{topic}" in pattern and len(pattern) > 15:
            return pattern
        else:
            return ""
    
    def _update_word_associations(self, query: str, response: str):
        """Update word associations for better understanding"""
        try:
            query_words = set(re.findall(r'\b\w+\b', query.lower()))
            response_words = set(re.findall(r'\b\w+\b', response.lower()))
            
            # Stop words to ignore
            stop_words = {
                'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 
                'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'
            }
            
            query_words = query_words - stop_words
            response_words = response_words - stop_words
            
            # Update associations
            for q_word in query_words:
                for r_word in response_words:
                    if (q_word not in self.word_associations[q_word] and 
                        q_word != r_word and len(r_word) > 2):
                        self.word_associations[q_word].append(r_word)
            
        except Exception as e:
            logging.error(f"❌ Word association update failed: {e}")
    
    def reinforcement_update(self, query: str, response: str, feedback: bool):
        """
        Enhanced reinforcement learning based on user feedback
        """
        try:
            query_key = self._normalize_query(query)
            
            if feedback:
                # Positive feedback - strengthen this pattern
                self.update_with_example(query, response, "reinforcement_positive")
                logging.info("👍 Positive reinforcement applied")
            else:
                # Negative feedback - remove or demote this example
                if query_key in self.learning_data:
                    # Remove matching responses
                    original_count = len(self.learning_data[query_key])
                    self.learning_data[query_key] = [
                        ex for ex in self.learning_data[query_key] 
                        if ex["response"] != response
                    ]
                    
                    # Log the removal
                    removed_count = original_count - len(self.learning_data[query_key])
                    if removed_count > 0:
                        logging.info(f"👎 Removed {removed_count} examples due to negative feedback")
                    
                    # If no examples left, remove the query key
                    if not self.learning_data[query_key]:
                        del self.learning_data[query_key]
                        logging.info(f"🗑️ Completely removed knowledge for '{query_key}'")
            
            self.performance_metrics["reinforcement_updates"] += 1
            self._save_learnings()
            
        except Exception as e:
            logging.error(f"❌ Reinforcement update failed: {e}")
    
    def find_similar_queries(self, query: str, threshold: float = 0.6) -> List[Tuple[str, float]]:
        """Find similar queries in learning data"""
        query_words = set(re.findall(r'\b\w+\b', query.lower()))
        similar = []
        
        for stored_query in self.learning_data.keys():
            stored_words = set(re.findall(r'\b\w+\b', stored_query.lower()))
            
            if query_words and stored_words:
                intersection = len(query_words.intersection(stored_words))
                union = len(query_words.union(stored_words))
                similarity = intersection / union if union > 0 else 0
                
                if similarity >= threshold:
                    similar.append((stored_query, similarity))
        
        # Sort by similarity score
        return sorted(similar, key=lambda x: x[1], reverse=True)
    
    def get_learning_stats(self) -> Dict:
        """Get comprehensive learning statistics"""
        unique_queries = len(self.learning_data)
        total_examples = sum(len(examples) for examples in self.learning_data.values())
        
        return {
            **self.performance_metrics,
            "unique_queries_learned": unique_queries,
            "total_learning_examples": total_examples,
            "response_patterns_count": len(self.response_patterns),
            "word_associations_count": len(self.word_associations),
            "learning_success_rate": (
                self.performance_metrics["successful_learns"] / 
                max(self.performance_metrics["training_examples"], 1)
            )
        }
    
    def export_learning_data(self, filepath: str = "data/learning_export.json"):
        """Export learning data for analysis"""
        try:
            export_data = {
                "learning_data_sample": dict(list(self.learning_data.items())[:20]),
                "response_patterns_sample": self.response_patterns[:10],
                "word_associations_sample": dict(list(self.word_associations.items())[:10]),
                "performance_metrics": self.performance_metrics,
                "export_timestamp": datetime.now().isoformat()
            }
            
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logging.info(f"📤 Learning data exported to {filepath}")
            
        except Exception as e:
            logging.error(f"❌ Learning data export failed: {e}")
    
    def get_response_patterns(self) -> List[str]:
        """Get learned response patterns for generator"""
        return self.response_patterns
    
    def clear_learning_data(self):
        """Clear all learning data"""
        self.learning_data.clear()
        self.response_patterns.clear()
        self.word_associations.clear()
        self._save_learnings()
        logging.info("🗑️ All learning data cleared")