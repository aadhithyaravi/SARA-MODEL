"""
🎨 HYBRID TEXT GENERATOR - Produces natural, human-readable responses
"""
import json
import random
import re
import logging
from typing import List, Dict, Optional
from collections import defaultdict, Counter
import os

logging.basicConfig(level=logging.INFO)

class HybridGenerator:
    """
    Hybrid text generator that combines pattern-based templates
    with Markov-style generation for natural responses
    """
    
    def __init__(self, patterns_path: str = "data/response_patterns.json"):
        self.patterns_path = patterns_path
        self.response_templates = []
        self.markov_chains = defaultdict(Counter)
        self.conversation_patterns = []
        
        self._load_templates()
        self._build_markov_chains()
        
        logging.info("🎨 Hybrid Generator initialized")
    
    def _load_templates(self):
        """Load response templates from file"""
        try:
            if os.path.exists(self.patterns_path):
                with open(self.patterns_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.response_templates = data.get("templates", [])
            else:
                self._create_default_templates()
                
            logging.info(f"📝 Loaded {len(self.response_templates)} response templates")
            
        except Exception as e:
            logging.error(f"❌ Failed to load templates: {e}")
            self._create_default_templates()
    
    def _create_default_templates(self):
        """Create default response templates"""
        self.response_templates = [
            "Based on available information, {topic} can be described as follows: {content}",
            "I found that {topic} involves several key aspects. Specifically, {content}",
            "Regarding {topic}, the main information indicates that {content}",
            "From what I understand about {topic}, the essential points are: {content}",
            "{topic} is an interesting subject. The core concepts include {content}",
            "When examining {topic}, we can see that {content}",
            "The research on {topic} shows that {content}",
            "In simple terms, {topic} can be explained as {content}",
            "Looking at {topic}, the fundamental understanding is that {content}",
            "To answer your question about {topic}, here's what I know: {content}"
        ]
        
        # Save default templates
        self._save_templates()
    
    def _save_templates(self):
        """Save templates to file"""
        try:
            os.makedirs(os.path.dirname(self.patterns_path), exist_ok=True)
            with open(self.patterns_path, 'w', encoding='utf-8') as f:
                json.dump({"templates": self.response_templates}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f"❌ Failed to save templates: {e}")
    
    def _build_markov_chains(self):
        """Build Markov chains from templates for natural generation"""
        for template in self.response_templates:
            # Clean template for Markov analysis
            clean_template = re.sub(r'\{[^}]+\}', '', template)
            words = clean_template.lower().split()
            
            # Build chain
            for i in range(len(words) - 1):
                current_word = words[i]
                next_word = words[i + 1]
                self.markov_chains[current_word][next_word] += 1
    
    def generate_response(self, query: str, query_type: str, content: str = None) -> str:
        """
        Generate natural response using hybrid approach
        Always returns complete, human-readable text without placeholders
        """
        topic = self._extract_topic(query)
        
        if content:
            # Generate from specific content
            return self._generate_from_content(topic, content)
        else:
            # Generate general response
            return self._generate_general_response(topic, query_type)
    
    def _extract_topic(self, query: str) -> str:
        """Extract main topic from query"""
        stop_words = {
            'what', 'is', 'are', 'the', 'a', 'an', 'can', 'you', 'tell', 'me', 
            'about', 'explain', 'describe', 'define', 'how', 'why', 'when', 'where'
        }
        
        words = [word for word in query.lower().split() if word not in stop_words and len(word) > 2]
        
        if words:
            # Return the most substantial words as topic
            return ' '.join(words[:3])
        else:
            return "your question"
    
    def _generate_from_content(self, topic: str, content: str) -> str:
        """
        Generate response from specific content
        Replaces placeholders with real content
        """
        try:
            # Select appropriate template
            template = random.choice(self.response_templates)
            
            # Clean and prepare content
            clean_content = self._clean_content(content)
            
            # Ensure content fits naturally
            if len(clean_content) > 300:
                sentences = re.split(r'[.!?]+', clean_content)
                clean_content = '. '.join(sentences[:2]) + '.' if len(sentences) > 1 else clean_content[:250] + '...'
            
            # Replace placeholders with actual content
            response = template.replace("{topic}", topic)
            response = response.replace("{content}", clean_content)
            
            # Ensure no placeholders remain
            response = re.sub(r'\{[^}]+\}', '', response)
            
            # Post-process for natural flow
            response = self._post_process_response(response)
            
            return response
            
        except Exception as e:
            logging.error(f"❌ Content generation failed: {e}")
            return self._generate_fallback_response(topic)
    
    def _clean_content(self, content: str) -> str:
        """Clean content for natural insertion"""
        # Remove excessive whitespace
        content = re.sub(r'\s+', ' ', content).strip()
        
        # Ensure proper sentence structure
        if content and content[0].islower():
            content = content[0].upper() + content[1:]
        
        return content
    
    def _generate_general_response(self, topic: str, query_type: str) -> str:
        """Generate general response when no specific content is available"""
        response_types = {
            'factual': [
                f"I can provide information about {topic}. The key aspects involve various important elements worth exploring.",
                f"When discussing {topic}, there are several perspectives to consider that make it an interesting subject.",
                f"{topic.capitalize()} encompasses multiple dimensions that are important to understand for comprehensive knowledge."
            ],
            'conversational': [
                "Hello! I'm here to help answer your questions and provide information.",
                "Hi there! Feel free to ask me anything you'd like to know.",
                "Greetings! I'm ready to assist with your inquiries and share knowledge."
            ],
            'technical': [
                f"For technical information about {topic}, I can explain the core concepts and principles involved.",
                f"Regarding {topic} from a technical perspective, there are fundamental aspects worth understanding.",
                f"The technical aspects of {topic} involve specific mechanisms and processes that operate systematically."
            ],
            'command': [
                "I can help with various functions and commands. What would you like me to do?",
                "Ready to assist with your commands and functions.",
                "I'm equipped to handle various tasks and functions. Just let me know what you need."
            ]
        }
        
        responses = response_types.get(query_type, response_types['factual'])
        response = random.choice(responses)
        
        return self._post_process_response(response)
    
    def _post_process_response(self, response: str) -> str:
        """Post-process response to ensure natural flow"""
        # Remove double spaces
        response = re.sub(r'\s+', ' ', response).strip()
        
        # Ensure proper capitalization
        if response and response[0].islower():
            response = response[0].upper() + response[1:]
        
        # Ensure proper ending punctuation
        if response and response[-1] not in '.!?':
            response += '.'
        
        # Fix common grammatical issues
        response = re.sub(r'\s+([,.!?])', r'\1', response)
        response = re.sub(r'\.\.+', '.', response)
        
        return response
    
    def _generate_fallback_response(self, topic: str) -> str:
        """Generate fallback response when generation fails"""
        fallbacks = [
            f"I understand you're asking about {topic}. This is an area where I'm still building my knowledge.",
            f"Regarding {topic}, I need to gather more specific information to provide a comprehensive answer.",
            f"{topic.capitalize()} is certainly worth exploring. I recommend checking additional sources for detailed information."
        ]
        
        return random.choice(fallbacks)
    
    def generate_from_content(self, content: str, query: str) -> str:
        """Public method to generate from content"""
        topic = self._extract_topic(query)
        return self._generate_from_content(topic, content)
    
    def learn_new_pattern(self, pattern: str):
        """Learn new response pattern from successful interactions"""
        if pattern not in self.response_templates:
            self.response_templates.append(pattern)
            self._build_markov_chains()  # Update Markov chains
            self._save_templates()
            logging.info("🎓 Learned new response pattern")
    
    def get_generator_stats(self) -> Dict:
        """Get generator statistics"""
        return {
            "templates_count": len(self.response_templates),
            "markov_chains_size": len(self.markov_chains),
            "patterns_file": self.patterns_path
        }