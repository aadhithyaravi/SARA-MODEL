# [file name]: assistant.py
"""
🧠 ENHANCED AI ASSISTANT - High accuracy with optimized performance
"""
import json
import re
import logging
import os
from typing import Dict, Tuple, Optional, List
from datetime import datetime
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class AIAssistant:
    """
    Enhanced AI Assistant with improved accuracy and performance optimization
    """
    
    def __init__(self, memory_path: str = "memory.json", model_loader=None):
        self.memory_path = memory_path
        self.model_loader = model_loader
        self.conversation_history: List[Tuple[str, str]] = []
        
        # Initialize components
        self.generator = None
        self.spelling_corrector = None
        self.function_executor = None
        self.trainer = None
        
        # Performance optimization
        self.response_cache = {}
        self.cache_size = 100
        self.confidence_threshold = 0.8
        
        # Load memory
        self.memory = self._load_memory()
        self._ensure_memory_structure()  # This method was missing!
        
        logging.info("🤖 Enhanced AI Assistant initialized")
    
    def _load_memory(self) -> Dict:
        """Load persistent memory from JSON file"""
        try:
            if os.path.exists(self.memory_path):
                with open(self.memory_path, 'r', encoding='utf-8') as f:
                    memory = json.load(f)
                    learned_count = len(memory.get('learned_responses', {}))
                    logging.info(f"💾 Memory loaded: {learned_count} responses")
                    return memory
            else:
                logging.info("💾 Creating new memory file")
                return self._create_default_memory()
        except Exception as e:
            logging.error(f"❌ Failed to load memory: {e}")
            return self._create_default_memory()
    
    def _create_default_memory(self) -> Dict:
        """Create default memory structure"""
        return {
            "learned_responses": {
                "what is python": "Python is a high-level programming language known for its simplicity and readability. It's widely used in web development, data science, AI, and automation.",
                "hello": "Hello! I'm your enhanced AI assistant. How can I help you today?",
                "hi": "Hi there! I'm here to assist you with accurate information.",
                "thank you": "You're welcome! Is there anything else you'd like to know?",
                "what is machine learning": "Machine learning is a subset of AI that enables computers to learn from data without explicit programming, using algorithms to identify patterns.",
                "how does ai work": "AI works by using algorithms and statistical models to analyze data, identify patterns, and make intelligent decisions or predictions.",
                "what is programming": "Programming is creating instructions for computers to execute, involving writing code to solve problems and build applications.",
                "explain algorithms": "Algorithms are step-by-step procedures for solving problems, fundamental to computer science for data processing and calculations.",
                "what are data structures": "Data structures are ways of organizing data for efficient access and modification, including arrays, lists, trees, and graphs."
            },
            "user_preferences": {},
            "conversation_patterns": {},
            "last_updated": datetime.now().isoformat()
        }
    
    def _ensure_memory_structure(self):
        """Ensure memory has all required keys - THIS WAS MISSING!"""
        required_keys = ["learned_responses", "user_preferences", "conversation_patterns"]
        for key in required_keys:
            if key not in self.memory:
                self.memory[key] = {}
                logging.info(f"💾 Added missing memory key: {key}")
        
        # Ensure last_updated exists
        if "last_updated" not in self.memory:
            self.memory["last_updated"] = datetime.now().isoformat()
    
    def save_memory(self):
        """Save memory to disk"""
        try:
            self.memory["last_updated"] = datetime.now().isoformat()
            with open(self.memory_path, 'w', encoding='utf-8') as f:
                json.dump(self.memory, f, indent=2, ensure_ascii=False)
            logging.info("💾 Memory saved successfully")
        except Exception as e:
            logging.error(f"❌ Failed to save memory: {e}")
    
    def _preprocess_query(self, query: str) -> str:
        """
        Enhanced query preprocessing with spelling correction
        """
        if not query or len(query.strip()) < 2:
            return query
        
        # Check cache first for performance
        cache_key = query.lower().strip()
        if cache_key in self.response_cache:
            return self.response_cache[cache_key]
        
        original_query = query
        
        # Step 1: Correct spelling and grammar
        if self.spelling_corrector:
            try:
                corrected_query = self.spelling_corrector.correct_text(query)
                if corrected_query != query:
                    logging.info(f"🔤 Query corrected: '{query}' -> '{corrected_query}'")
                query = corrected_query
            except Exception as e:
                logging.warning(f"🔤 Spelling correction failed: {e}")
                # Continue with original query
        
        # Step 2: Normalize query
        normalized = ' '.join(query.lower().split())
        normalized = re.sub(r'[^\w\s]', '', normalized)
        
        # Cache the result
        self._add_to_cache(cache_key, normalized)
        
        return normalized
    
    def _classify_query(self, query: str) -> Tuple[str, float]:
        """
        Enhanced query classification with better intent detection
        """
        query_lower = query.lower().strip()
        scores = {'factual': 0.0, 'conversational': 0.0, 'technical': 0.0, 'command': 0.0}
        
        base_score = 0.1
        
        # Enhanced command detection
        command_patterns = {
            'time': ['time', 'current time', 'what time is it', 'tell me the time'],
            'date': ['date', 'today\'s date', 'what is today', 'current date'],
            'calculate': ['calculate', 'compute', 'math', 'what is', 'how much is'],
            'joke': ['joke', 'tell me a joke', 'make me laugh'],
            'system': ['system info', 'system information', 'os info', 'system details']
        }
        
        for category, patterns in command_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                scores['command'] += 0.8
        
        # Technical questions with weighted scoring
        tech_terms = {
            'python': 0.9, 'java': 0.8, 'javascript': 0.8, 'code': 0.7, 'program': 0.8,
            'algorithm': 0.9, 'data structure': 0.9, 'function': 0.7, 'class': 0.7,
            'machine learning': 0.95, 'ai': 0.8, 'neural network': 0.9, 'database': 0.8,
            'sql': 0.8, 'html': 0.7, 'css': 0.7, 'react': 0.7, 'node': 0.7
        }
        
        for term, weight in tech_terms.items():
            if term in query_lower:
                scores['technical'] += weight * 0.5  # Reduce individual impact
        
        # Factual questions
        question_words = ['what', 'who', 'when', 'where', 'why', 'how']
        if any(word in query_lower for word in question_words):
            scores['factual'] += 0.7
        
        explanation_words = ['explain', 'describe', 'define', 'tell me about']
        if any(word in query_lower for word in explanation_words):
            scores['factual'] += 0.5
        
        # Conversational
        greeting_words = ['hello', 'hi', 'hey', 'greetings']
        if any(word in query_lower for word in greeting_words):
            scores['conversational'] += 0.9
        
        farewell_words = ['thank', 'thanks', 'bye', 'goodbye', 'see you']
        if any(word in query_lower for word in farewell_words):
            scores['conversational'] += 0.7
        
        # Add base score to all
        for key in scores:
            scores[key] += base_score
        
        # Determine best match with confidence calibration
        best_type = max(scores, key=scores.get)
        confidence = min(scores[best_type], 1.0)
        
        # Confidence calibration based on score dominance
        score_values = list(scores.values())
        if max(score_values) > sum(score_values) * 0.6:  # Clear winner
            confidence = min(confidence * 1.2, 0.95)
        elif max(score_values) < sum(score_values) * 0.4:  # Unclear
            confidence = max(confidence * 0.7, 0.3)
        
        logging.info(f"🔍 Query classified as '{best_type}' with confidence {confidence:.2f}")
        return best_type, confidence
    
    def _check_local_knowledge(self, query: str) -> Optional[str]:
        """
        Enhanced local knowledge check with multiple matching strategies
        """
        processed_query = self._preprocess_query(query)
        
        # 1. Check exact match in learned_responses
        if processed_query in self.memory["learned_responses"]:
            response = self.memory["learned_responses"][processed_query]
            logging.info("💾 Found exact match in learned_responses")
            return response
        
        # 2. Check fuzzy matches with improved threshold
        best_match = None
        best_similarity = 0.0
        
        for stored_query, response in self.memory["learned_responses"].items():
            similarity = self._calculate_enhanced_similarity(processed_query, stored_query)
            
            if similarity > best_similarity and similarity > 0.75:  # Adjusted threshold
                best_similarity = similarity
                best_match = response
        
        if best_match:
            logging.info(f"💾 Found similarity match (score: {best_similarity:.2f})")
            return best_match
        
        # 3. Try model prediction with improved validation
        if self.model_loader and self.model_loader.is_loaded:
            model_response = self.model_loader.predict(processed_query)
            if model_response and self._validate_enhanced_response(query, model_response):
                logging.info("🤖 Using validated model response")
                return model_response
        
        return None

    def _calculate_enhanced_similarity(self, query1: str, query2: str) -> float:
        """Calculate enhanced similarity between two queries"""
        words1 = set(query1.split())
        words2 = set(query2.split())
        
        if not words1 or not words2:
            return 0.0
        
        # Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        jaccard_sim = intersection / union if union > 0 else 0.0
        
        # Word order similarity bonus
        order_bonus = self._calculate_order_similarity(query1, query2)
        
        # Combined score
        similarity = (jaccard_sim * 0.7) + (order_bonus * 0.3)
        
        return similarity

    def _calculate_order_similarity(self, query1: str, query2: str) -> float:
        """Calculate word order similarity"""
        words1 = query1.split()
        words2 = query2.split()
        
        if len(words1) != len(words2) or len(words1) < 2:
            return 0.0
        
        matching_positions = 0
        for i in range(min(len(words1), len(words2))):
            if words1[i] == words2[i]:
                matching_positions += 1
        
        return matching_positions / len(words1)

    def _validate_enhanced_response(self, query: str, response: str) -> bool:
        """
        Enhanced response validation with multiple criteria
        """
        if not response or len(response.strip()) < 10:
            return False
        
        # Check for uncertainty indicators
        uncertainty_indicators = [
            "sorry", "i don't know", "i don't understand", "i cannot",
            "i'm not sure", "no information", "limited knowledge",
            "i'm unable to", "i don't have"
        ]
        
        response_lower = response.lower()
        if any(indicator in response_lower for indicator in uncertainty_indicators):
            return False
        
        # Check for proper sentence structure
        if not any(punct in response for punct in '.!?'):
            return False
        
        # Check relevance to query
        if not self._check_relevance(query, response):
            return False
        
        return True

    def _check_relevance(self, query: str, response: str) -> bool:
        """Check if response is relevant to query"""
        query_words = set(re.findall(r'\b\w+\b', query.lower()))
        response_words = set(re.findall(r'\b\w+\b', response.lower()))
        
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
            'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did'
        }
        
        query_words = query_words - stop_words
        response_words = response_words - stop_words
        
        # Check for meaningful overlap
        meaningful_overlap = len(query_words.intersection(response_words))
        
        # For technical queries, require at least 1 meaningful overlap
        if len(query_words) > 0 and meaningful_overlap == 0:
            return False
        
        return True

    def _is_quality_response(self, response: str) -> bool:
        """Enhanced quality checking"""
        if not response or len(response.strip()) < 10:
            return False
        
        # Check for placeholder patterns
        placeholder_patterns = [r'\{[^}]+\}', r'\[\[.*\]\]', r'<.*>']
        for pattern in placeholder_patterns:
            if re.search(pattern, response):
                return False
        
        # Check for low-confidence indicators
        low_confidence_indicators = [
            "i don't know", "i'm not sure", "i cannot answer",
            "no information", "limited knowledge", "sorry, i",
            "i don't have", "i'm unable to"
        ]
        
        response_lower = response.lower()
        for indicator in low_confidence_indicators:
            if indicator in response_lower:
                return False
        
        # Check for proper sentence structure
        if not any(punct in response for punct in '.!?'):
            return False
        
        return True

    def process_query(self, query: str) -> str:
        """
        Enhanced query processing with improved accuracy
        """
        logging.info(f"🔍 Processing query: '{query}'")
        
        # Add to conversation history
        self.conversation_history.append(("user", query))
        
        # Step 1: Check for trigger words and execute functions
        if self.function_executor:
            try:
                trigger_response = self.function_executor.check_triggers(query)
                if trigger_response:
                    logging.info("🎯 Using trigger function response")
                    self.conversation_history.append(("assistant", trigger_response))
                    return trigger_response
            except Exception as e:
                logging.warning(f"🎯 Trigger execution failed: {e}")
        
        # Step 2: Enhanced local knowledge check
        local_response = self._check_local_knowledge(query)
        
        if local_response and self._is_quality_response(local_response):
            logging.info("🚀 Using high-quality local knowledge response")
            final_response = local_response
        else:
            # Step 3: Enhanced fallback with better classification
            query_type, confidence = self._classify_query(query)
            final_response = self._get_enhanced_fallback_response(query, query_type, confidence)
        
        # Step 4: Ensure response quality
        final_response = self._ensure_natural_response(final_response)
        
        # Update conversation history
        self.conversation_history.append(("assistant", final_response))
        
        # Maintain conversation history size
        if len(self.conversation_history) > 50:
            self.conversation_history = self.conversation_history[-40:]
        
        logging.info(f"✅ Response generated: {final_response[:100]}...")
        return final_response

    def _get_enhanced_fallback_response(self, query: str, query_type: str, confidence: float) -> str:
        """Get enhanced fallback response based on query type and confidence"""
        
        # Try model loader with lower threshold
        if self.model_loader and self.model_loader.is_loaded:
            try:
                model_response = self.model_loader.predict(query)
                if model_response and self._validate_enhanced_response(query, model_response):
                    logging.info("🤖 Using model response as fallback")
                    return model_response
            except Exception as e:
                logging.warning(f"🤖 Model prediction failed: {e}")
        
        # Enhanced fallback responses based on type and confidence
        processed_query = self._preprocess_query(query)
        
        if query_type == 'technical':
            if confidence > 0.7:
                return f"I can provide detailed technical information about {processed_query}. This involves core concepts that I can explain clearly."
            else:
                return f"Regarding {processed_query}, I can offer technical explanations and examples to help you understand the concepts better."
        
        elif query_type == 'factual':
            if confidence > 0.7:
                return f"I can provide accurate information about {processed_query}. Let me share the key details and context."
            else:
                return f"About {processed_query}, I have knowledge that can help answer your question. Could you specify what you'd like to know?"
        
        elif query_type == 'conversational':
            return "I'm here to help with your questions! Feel free to ask me about technology, calculations, or use commands like 'time', 'date', or 'calculate'."
        
        elif query_type == 'command':
            return "I can help with various functions including time, date, calculations, system info, and file operations. What would you like me to do?"
        
        else:
            return f"I want to provide accurate information about {processed_query}. Could you provide more context or rephrase your question?"

    def _ensure_natural_response(self, response: str) -> str:
        """Ensure response is natural and well-formatted"""
        # Remove any potential placeholder patterns
        response = re.sub(r'\{[^}]+\}', '', response)
        response = re.sub(r'\[\[.*\]\]', '', response)
        response = re.sub(r'<.*?>', '', response)
        
        # Ensure proper sentence structure
        response = response.strip()
        if response and not response[0].isupper():
            response = response[0].upper() + response[1:]
        
        if response and response[-1] not in '.!?':
            response += '.'
        
        # Fix common response issues
        response = re.sub(r'\s+([,.!?])', r'\1', response)
        response = re.sub(r'\.\.+', '.', response)
        response = re.sub(r'\s+', ' ', response).strip()
        
        return response

    def _add_to_cache(self, key: str, value: str):
        """Add to response cache with size management"""
        if len(self.response_cache) >= self.cache_size:
            # Remove oldest entry
            oldest_key = next(iter(self.response_cache))
            del self.response_cache[oldest_key]
        
        self.response_cache[key] = value

    def get_conversation_stats(self) -> Dict:
        """Get conversation statistics"""
        return {
            "total_exchanges": len(self.conversation_history) // 2,
            "memory_responses": len(self.memory.get("learned_responses", {})),
            "model_loaded": self.model_loader.is_loaded if self.model_loader else False,
            "spelling_corrector": self.spelling_corrector is not None,
            "function_executor": self.function_executor is not None,
            "cache_size": len(self.response_cache),
            "last_updated": self.memory.get("last_updated", "unknown")
        }

    def provide_feedback(self, query: str, response: str, is_positive: bool):
        """Provide feedback for reinforcement learning"""
        if self.trainer:
            try:
                self.trainer.reinforcement_update(query, response, is_positive)
                logging.info("📝 Feedback recorded for reinforcement learning")
            except Exception as e:
                logging.warning(f"📝 Feedback recording failed: {e}")

    def add_custom_response(self, query: str, response: str):
        """Add custom response to memory"""
        normalized_query = self._preprocess_query(query)
        self.memory["learned_responses"][normalized_query] = response
        self.save_memory()
        logging.info(f"💾 Added custom response for: '{normalized_query}'")

    def get_available_functions(self) -> List[str]:
        """Get list of available functions"""
        if self.function_executor:
            return self.function_executor.get_available_triggers()
        return []

    def clear_conversation_history(self):
        """Clear conversation history"""
        self.conversation_history.clear()
        logging.info("🗑️ Conversation history cleared")

    def optimize_performance(self):
        """Optimize assistant performance"""
        # Clear cache if too large
        if len(self.response_cache) > self.cache_size:
            self.response_cache.clear()
            logging.info("🔄 Performance cache cleared")
        
        # Save memory if many changes
        self.save_memory()