"""
🧠 CORE AI ASSISTANT - Highly accurate with advanced spelling correction
"""
import json
import re
import logging
import os
from typing import Dict, Tuple, Optional, List
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class AIAssistant:
    """
    Highly accurate assistant with advanced spelling correction and no web learning
    """
    
    def __init__(self, memory_path: str = "memory.json", model_loader=None):
        self.memory_path = memory_path
        self.model_loader = model_loader
        self.conversation_history: List[Tuple[str, str]] = []
           
        # Initialize components
        self.generator = None
        self.spelling_corrector = None  # NEW: Spelling corrector
        self.function_executor = None
        self.trainer = None
        
        # Load memory
        self.memory = self._load_memory()
        self._ensure_memory_structure()
        
        logging.info("🤖 AI Assistant initialized with advanced spelling correction")
    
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
                "what is python": "Python is a high-level programming language known for its simplicity and readability. It's widely used in web development, data science, and automation.",
                "hello": "Hello! How can I help you today?",
                "hi": "Hello! How can I assist you?",
                "thank you": "You're welcome! Is there anything else you'd like to know?",
                "what is machine learning": "Machine learning is a subset of artificial intelligence that enables computers to learn from data without explicit programming. It includes techniques like supervised learning, unsupervised learning, and reinforcement learning.",
                "how does ai work": "Artificial intelligence works by using algorithms and statistical models to analyze data, identify patterns, and make decisions or predictions based on that analysis.",
                "what is programming": "Programming is the process of creating instructions for computers to execute. It involves writing code in programming languages to solve problems and build applications.",
                "explain algorithms": "Algorithms are step-by-step procedures or formulas for solving problems. They are fundamental to computer science and are used for data processing, calculations, and automated reasoning.",
                "what are data structures": "Data structures are ways of organizing and storing data in computers so that it can be accessed and modified efficiently. Common examples include arrays, linked lists, stacks, queues, trees, and graphs."
            },
            "user_preferences": {},
            "conversation_patterns": {},
            "last_updated": datetime.now().isoformat()
        }
    
    def _ensure_memory_structure(self):
        """Ensure memory has all required keys"""
        required_keys = ["learned_responses", "user_preferences", "conversation_patterns"]
        for key in required_keys:
            if key not in self.memory:
                self.memory[key] = {}
    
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
        NEW: Advanced query preprocessing with spelling correction
        """
        if not query or len(query.strip()) < 2:
            return query
        
        # Step 1: Correct spelling and grammar
        if self.spelling_corrector:
            corrected_query = self.spelling_corrector.correct_text(query)
            if corrected_query != query:
                logging.info(f"🔤 Query corrected: '{query}' -> '{corrected_query}'")
            query = corrected_query
        
        # Step 2: Normalize query
        query = self._normalize_query(query)
        
        return query
    
    def _classify_query(self, query: str) -> Tuple[str, float]:
        """
        Enhanced query classification with better intent detection
        """
        query_lower = query.lower().strip()
        scores = {'factual': 0.0, 'conversational': 0.0, 'technical': 0.0, 'command': 0.0}
        
        base_score = 0.1
        
        # Check for command/function triggers
        if any(word in query_lower for word in ['time', 'date', 'calculate', 'joke', 'quote', 'system info']):
            scores['command'] += 0.9
        
        # Technical questions
        tech_terms = ['python', 'java', 'code', 'program', 'algorithm', 'data structure', 
                     'function', 'class', 'object', 'variable', 'loop', 'conditional',
                     'machine learning', 'ai', 'neural network', 'database', 'sql']
        if any(term in query_lower for term in tech_terms):
            scores['technical'] += 0.8
        
        # Factual questions
        if any(word in query_lower for word in ['what', 'who', 'when', 'where', 'why', 'how']):
            scores['factual'] += 0.7
        
        if any(word in query_lower for word in ['explain', 'describe', 'define', 'tell me about']):
            scores['factual'] += 0.5
        
        # Conversational
        if any(word in query_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            scores['conversational'] += 0.9
        
        if any(word in query_lower for word in ['thank', 'thanks', 'bye', 'goodbye']):
            scores['conversational'] += 0.7
        
        # Add base score to all
        for key in scores:
            scores[key] += base_score
        
        # Determine best match
        best_type = max(scores, key=scores.get)
        confidence = min(scores[best_type], 1.0)
        
        # Boost confidence for clear matches
        if confidence > 0.7:
            confidence = min(confidence * 1.2, 1.0)
        
        logging.info(f"🔍 Query classified as '{best_type}' with confidence {confidence:.2f}")
        return best_type, confidence
    
    def _check_local_knowledge(self, query: str) -> Optional[str]:
        """
        Enhanced local knowledge check with spelling-tolerant matching
        """
        # Preprocess query first
        processed_query = self._preprocess_query(query)
        
        # 1. Check exact match in learned_responses
        if processed_query in self.memory["learned_responses"]:
            response = self.memory["learned_responses"][processed_query]
            logging.info("💾 Found exact match in learned_responses")
            return response
        
        # 2. Check fuzzy matches with HIGH accuracy threshold
        best_match = None
        best_similarity = 0.0
        
        for stored_query, response in self.memory["learned_responses"].items():
            similarity = self._calculate_similarity(processed_query, stored_query)
            
            if similarity > best_similarity and similarity > 0.85:  # Very high threshold
                best_similarity = similarity
                best_match = response
        
        if best_match:
            logging.info(f"💾 Found high-similarity match (similarity: {best_similarity:.2f})")
            return best_match
        
        # 3. Try model prediction with enhanced accuracy
        if self.model_loader and self.model_loader.is_loaded:
            model_response = self.model_loader.predict(processed_query)
            if (model_response and 
                self._is_quality_response(model_response) and
                self._is_model_response_relevant(processed_query, model_response)):
                logging.info("🤖 Model provided accurate response")
                return model_response
        
        return None
    
    def _is_model_response_relevant(self, query: str, response: str) -> bool:
        """
        Enhanced relevance checking
        """
        query_lower = query.lower()
        response_lower = response.lower()
        
        # Extract meaningful terms
        query_terms = set(re.findall(r'\b\w+\b', query_lower))
        response_terms = set(re.findall(r'\b\w+\b', response_lower))
        
        # Remove common stop words
        stop_words = {'what', 'is', 'are', 'the', 'a', 'an', 'tell', 'me', 'about', 'you', 'your'}
        query_terms = query_terms - stop_words
        response_terms = response_terms - stop_words
        
        # Check for meaningful overlap
        meaningful_overlap = len(query_terms.intersection(response_terms))
        
        # Require at least 2 meaningful terms to overlap for technical queries
        if len(query_terms) >= 3 and meaningful_overlap < 2:
            return False
        
        # For shorter queries, require at least 1 meaningful overlap
        if len(query_terms) > 0 and meaningful_overlap == 0:
            return False
        
        return True
    
    def _normalize_query(self, query: str) -> str:
        """Normalize query for consistent matching"""
        normalized = ' '.join(query.lower().split())
        normalized = re.sub(r'[^\w\s]', '', normalized)
        return normalized
    
    def _calculate_similarity(self, query1: str, query2: str) -> float:
        """Calculate similarity between two queries using advanced Jaccard index"""
        words1 = set(query1.split())
        words2 = set(query2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        base_similarity = intersection / union if union > 0 else 0.0
        
        # Boost similarity for longer matches
        if len(words1) >= 3 and len(words2) >= 3:
            word_pairs_similar = sum(1 for w1 in words1 for w2 in words2 
                                   if self._calculate_word_similarity(w1, w2) > 0.8)
            if word_pairs_similar > 0:
                base_similarity = min(base_similarity + (word_pairs_similar * 0.1), 1.0)
        
        return base_similarity
    
    def _calculate_word_similarity(self, word1: str, word2: str) -> float:
        """Calculate similarity between individual words"""
        if word1 == word2:
            return 1.0
        
        # Check for common prefixes/suffixes
        min_len = min(len(word1), len(word2))
        if min_len > 3:
            prefix_match = 0
            for i in range(min_len):
                if word1[i] == word2[i]:
                    prefix_match += 1
                else:
                    break
            if prefix_match >= min_len * 0.7:
                return 0.8
        
        return 0.0
    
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
        Enhanced query processing with spelling correction and high accuracy
        """
        logging.info(f"🔍 Processing query: '{query}'")
        
        # Add to conversation history
        self.conversation_history.append(("user", query))
        
        # Step 0: Check for trigger words and execute functions
        if self.function_executor:
            trigger_response = self.function_executor.check_triggers(query)
            if trigger_response:
                logging.info("🎯 Using trigger function response")
                self.conversation_history.append(("assistant", trigger_response))
                return trigger_response
        
        # Step 1: Enhanced local knowledge check with spelling correction
        local_response = self._check_local_knowledge(query)
        
        if local_response and self._is_quality_response(local_response):
            logging.info("🚀 Using high-accuracy local knowledge response")
            final_response = local_response
        else:
            # Step 2: Enhanced fallback response
            query_type, confidence = self._classify_query(query)
            final_response = self._get_enhanced_fallback_response(query, query_type, confidence)
        
        # Ensure response is natural and complete
        final_response = self._ensure_natural_response(final_response)
        
        # Update conversation history
        self.conversation_history.append(("assistant", final_response))
        
        # Maintain conversation history size
        if len(self.conversation_history) > 50:
            self.conversation_history = self.conversation_history[-40:]
        
        logging.info(f"✅ High-accuracy response generated: {final_response[:100]}...")
        return final_response
    
    def _get_enhanced_fallback_response(self, query: str, query_type: str, confidence: float) -> str:
        """Get enhanced fallback response based on query type"""
        # Preprocess query for better understanding
        processed_query = self._preprocess_query(query)
        
        if query_type == 'technical':
            return f"I understand you're asking about {processed_query}. This appears to be a technical topic where I can provide detailed explanations based on programming concepts and computer science fundamentals."
        
        elif query_type == 'factual':
            return f"Regarding {processed_query}, I can provide information based on established knowledge in computer science and technology. Could you clarify if you're looking for definitions, explanations, or comparisons?"
        
        elif query_type == 'conversational':
            return "I'm here to help with your questions! Feel free to ask me about programming, technology concepts, or use commands like 'time', 'date', or 'calculate'."
        
        elif query_type == 'command':
            return "I can help with various functions. Try asking about time, date, calculations, jokes, or system information."
        
        else:
            return f"I want to provide you with accurate information about {processed_query}. Could you provide more context or rephrase your question for better understanding?"
    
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
        
        return response
    
    def get_conversation_stats(self) -> Dict:
        """Get conversation statistics"""
        return {
            "total_exchanges": len(self.conversation_history) // 2,
            "memory_responses": len(self.memory.get("learned_responses", {})),
            "model_loaded": self.model_loader.is_loaded if self.model_loader else False,
            "spelling_corrector": self.spelling_corrector is not None,
            "function_executor": self.function_executor is not None,
            "last_updated": self.memory.get("last_updated", "unknown")
        }
    
    def provide_feedback(self, query: str, response: str, is_positive: bool):
        """Provide feedback for reinforcement learning"""
        if self.trainer:
            self.trainer.reinforcement_update(query, response, is_positive)
            logging.info("📝 Feedback recorded for reinforcement learning")
    
    def add_custom_response(self, query: str, response: str):
        """Add custom response to memory"""
        normalized_query = self._normalize_query(query)
        self.memory["learned_responses"][normalized_query] = response
        self.save_memory()
        logging.info(f"💾 Added custom response for: '{normalized_query}'")