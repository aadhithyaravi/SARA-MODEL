# [file name]: model_loader.py
"""
🎯 PRODIGY MODEL LOADER - Fixed model loading with architecture compatibility
"""
import torch
import torch.nn as nn
import logging
import json
import os
import random
from typing import Optional, Dict, List
import re

logging.basicConfig(level=logging.INFO)

class AdaptiveModel(nn.Module):
    """Adaptive model that matches any loaded architecture"""
    def __init__(self, input_size=100, hidden_sizes=[128, 64], output_size=10):
        super(AdaptiveModel, self).__init__()
        self.layers = nn.ModuleList()
        
        # Build dynamic layers
        sizes = [input_size] + hidden_sizes + [output_size]
        for i in range(len(sizes)-1):
            self.layers.append(nn.Linear(sizes[i], sizes[i+1]))
        
        self.relu = nn.ReLU()
        self.softmax = nn.Softmax(dim=1)
        self.dropout = nn.Dropout(0.1)
        
    def forward(self, x):
        for i, layer in enumerate(self.layers):
            x = layer(x)
            if i < len(self.layers) - 1:  # No activation after last layer
                x = self.relu(x)
                x = self.dropout(x)
        return self.softmax(x)

class ModelLoader:
    """Enhanced Prodigy Model with pattern-intent reasoning"""
    
    def __init__(self, model_path: str = "models/chatbot_model.pth"):
        self.model_path = model_path
        self.model = None
        self.input_size = 100
        self.output_size = 10
        self.vocabulary = []
        self.intents = []
        self.intents_data = []
        self.is_loaded = False
        
        # Pattern-intent mappings
        self.pattern_responses = {
            'ask_definition': "The term '{concept}' means {definition}.",
            'request_code': "Here's the {language} code to {task}:\n```{language}\n{code}\n```",
            'compare_concepts': "The main difference between {concept1} and {concept2} is {difference}.",
            'explain_concept': "Let me explain {concept}: {explanation}",
            'troubleshoot_error': "To fix the error '{error}', check {reason} and apply {solution}.",
            'provide_example': "Here's an example of {concept}: {example}",
            'list_features': "The key features of {concept} include: {features}"
        }
        
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize model with robust error handling"""
        try:
            # Try to load the main model
            if os.path.exists(self.model_path):
                self._load_existing_model()
            else:
                self._create_fallback_model()
                
            self._load_supporting_data()
            self.is_loaded = True
            logging.info("🤖 Prodigy Model initialized successfully")
            
        except Exception as e:
            logging.error(f"❌ Model initialization failed: {e}")
            self._create_fallback_model()
            self.is_loaded = True
    
    def _load_existing_model(self):
        """Load existing model with architecture detection and compatibility fixes"""
        try:
            state_dict = torch.load(self.model_path, map_location='cpu')
            logging.info(f"✅ Loading model from {self.model_path}")
            
            # FIX: Check for old model format and remap keys
            state_dict = self._fix_model_keys(state_dict)
            
            # Detect architecture from state dict
            layer_sizes = self._analyze_architecture(state_dict)
            
            if layer_sizes:
                self.input_size = layer_sizes[0]
                self.output_size = layer_sizes[-1]
                self.model = AdaptiveModel(
                    input_size=self.input_size,
                    hidden_sizes=layer_sizes[1:-1],
                    output_size=self.output_size
                )
                
                # FIX: Load state dict with strict=False to handle minor mismatches
                self.model.load_state_dict(state_dict, strict=False)
                logging.info(f"📐 Model architecture: input={self.input_size}, output={self.output_size}")
            else:
                self._create_compatible_model(state_dict)
                
            self.model.eval()
            
        except Exception as e:
            logging.warning(f"⚠️ Could not load existing model: {e}")
            self._create_fallback_model()
    
    def _fix_model_keys(self, state_dict: Dict) -> Dict:
        """Fix model key mismatches between old and new model formats"""
        new_state_dict = {}
        key_mappings = {
            # Map old format (fc1, fc2, fc3) to new format (layers.0, layers.1, layers.2)
            'fc1.weight': 'layers.0.weight',
            'fc1.bias': 'layers.0.bias',
            'fc2.weight': 'layers.1.weight', 
            'fc2.bias': 'layers.1.bias',
            'fc3.weight': 'layers.2.weight',
            'fc3.bias': 'layers.2.bias'
        }
        
        for old_key, new_key in key_mappings.items():
            if old_key in state_dict:
                new_state_dict[new_key] = state_dict[old_key]
                logging.info(f"🔄 Remapped key: {old_key} -> {new_key}")
            elif new_key in state_dict:
                # Key is already in new format
                new_state_dict[new_key] = state_dict[new_key]
        
        # If no mappings were found, return original state dict
        if not new_state_dict:
            logging.info("🔄 No key remapping needed, using original state dict")
            return state_dict
        
        # Add any remaining keys that weren't mapped
        for key, value in state_dict.items():
            if key not in key_mappings and key not in new_state_dict.values():
                new_state_dict[key] = value
        
        return new_state_dict
    
    def _analyze_architecture(self, state_dict: Dict) -> list:
        """Analyze state dict to determine layer sizes"""
        layer_sizes = []
        
        # Look for layer weights in the state dict
        weight_keys = [k for k in state_dict.keys() if 'weight' in k and 'layers' in k]
        if not weight_keys:
            # Try alternative naming patterns
            weight_keys = [k for k in state_dict.keys() if 'weight' in k]
        
        # Sort keys to maintain layer order
        weight_keys.sort()
        
        for key in weight_keys:
            tensor = state_dict[key]
            if len(tensor.shape) == 2:
                if not layer_sizes:
                    layer_sizes.append(tensor.shape[1])  # input size
                layer_sizes.append(tensor.shape[0])      # output size
        
        return layer_sizes if len(layer_sizes) > 1 else None
    
    def _create_compatible_model(self, state_dict: Dict):
        """Create model compatible with state dict"""
        try:
            # Try to infer architecture from state dict
            layer_sizes = self._analyze_architecture(state_dict)
            if layer_sizes:
                self.input_size = layer_sizes[0]
                self.output_size = layer_sizes[-1]
                hidden_sizes = layer_sizes[1:-1] if len(layer_sizes) > 2 else [64]
                
                self.model = AdaptiveModel(
                    input_size=self.input_size,
                    hidden_sizes=hidden_sizes,
                    output_size=self.output_size
                )
            
            # Load with strict=False to handle any remaining mismatches
            self.model.load_state_dict(state_dict, strict=False)
            logging.info("🔄 Loaded model with compatible architecture")
        except Exception as e:
            logging.warning(f"⚠️ Compatible model creation failed: {e}")
            self._create_fallback_model()
    
    def _create_fallback_model(self):
        """Create fallback model when loading fails"""
        logging.info("🔄 Creating fallback Prodigy Model")
        self.model = AdaptiveModel(input_size=100, output_size=8)
        self.input_size = 100
        self.output_size = 8
    
    def _load_supporting_data(self):
        """Load vocabulary, intents, and other supporting data"""
        try:
            # Load intents from your specific path
            intents_paths = [
                "data/intents.json",
                "models/intents.json", 
                "intents.json"
            ]
            
            for path in intents_paths:
                if os.path.exists(path):
                    with open(path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        self.intents_data = data.get('intents', [])
                        # Extract tags and patterns for quick lookup
                        self.intents = [intent.get('tag', '') for intent in self.intents_data]
                    logging.info(f"🎯 Loaded {len(self.intents_data)} intents from {path}")
                    break
            
            # Load vocabulary from intents patterns
            self._build_vocabulary_from_intents()
            
            if not self.intents:
                self.intents = ['greeting', 'question', 'help', 'technical', 'unknown']
                
        except Exception as e:
            logging.warning(f"⚠️ Could not load supporting data: {e}")
    
    def _build_vocabulary_from_intents(self):
        """Build vocabulary from intents patterns"""
        vocabulary_set = set()
        for intent in self.intents_data:
            for pattern in intent.get('patterns', []):
                # Tokenize pattern and add to vocabulary
                tokens = self._tokenize(pattern)
                vocabulary_set.update(tokens)
        
        self.vocabulary = list(vocabulary_set)
        logging.info(f"📚 Built vocabulary with {len(self.vocabulary)} words from intents")
    
    def _tokenize(self, text: str) -> list:
        """Tokenize text into words"""
        return re.findall(r'\b\w+\b', text.lower())
    
    def _detect_intent_pattern(self, text: str) -> tuple:
        """Detect intent and extract patterns from text"""
        text_lower = text.lower()
        
        # Intent pattern matching
        if any(word in text_lower for word in ['what is', 'define', 'meaning of']):
            concept = self._extract_concept(text_lower, ['what is', 'define', 'meaning of'])
            return 'ask_definition', {'concept': concept}
        
        elif any(word in text_lower for word in ['code for', 'how to code', 'program for']):
            task = self._extract_concept(text_lower, ['code for', 'how to code', 'program for'])
            language = self._detect_language(text_lower)
            return 'request_code', {'task': task, 'language': language}
        
        elif any(word in text_lower for word in ['difference between', 'compare', 'vs']):
            concepts = self._extract_comparison_concepts(text_lower)
            return 'compare_concepts', {'concept1': concepts[0], 'concept2': concepts[1]}
        
        elif any(word in text_lower for word in ['explain', 'describe', 'tell me about']):
            concept = self._extract_concept(text_lower, ['explain', 'describe', 'tell me about'])
            return 'explain_concept', {'concept': concept}
        
        elif any(word in text_lower for word in ['error', 'fix', 'problem with']):
            error = self._extract_concept(text_lower, ['error', 'fix', 'problem with'])
            return 'troubleshoot_error', {'error': error}
        
        elif any(word in text_lower for word in ['example of', 'show me example']):
            concept = self._extract_concept(text_lower, ['example of', 'show me example'])
            return 'provide_example', {'concept': concept}
        
        elif any(word in text_lower for word in ['features of', 'what can', 'capabilities of']):
            concept = self._extract_concept(text_lower, ['features of', 'what can', 'capabilities of'])
            return 'list_features', {'concept': concept}
        
        return 'unknown', {}
    
    def _extract_concept(self, text: str, patterns: list) -> str:
        """Extract concept from text using patterns"""
        for pattern in patterns:
            if pattern in text:
                concept = text.split(pattern)[-1].strip()
                # Clean up the concept
                concept = re.sub(r'[?.,!]', '', concept)
                return concept.title()
        return "this concept"
    
    def _extract_comparison_concepts(self, text: str) -> tuple:
        """Extract two concepts for comparison"""
        if 'difference between' in text:
            parts = text.split('difference between')[-1].split(' and ')
        elif 'compare' in text:
            parts = text.split('compare')[-1].split(' and ')
        elif ' vs ' in text:
            parts = text.split(' vs ')
        else:
            return ("concept A", "concept B")
        
        if len(parts) >= 2:
            return (parts[0].strip().title(), parts[1].strip().title())
        return ("concept A", "concept B")
    
    def _detect_language(self, text: str) -> str:
        """Detect programming language from text"""
        languages = {
            'python': ['python', 'py'],
            'javascript': ['javascript', 'js'],
            'java': ['java'],
            'c++': ['c++', 'cpp'],
            'c#': ['c#', 'csharp'],
            'php': ['php'],
            'ruby': ['ruby'],
            'go': ['go', 'golang'],
            'swift': ['swift'],
            'kotlin': ['kotlin']
        }
        
        for lang, keywords in languages.items():
            if any(keyword in text for keyword in keywords):
                return lang
        return "python"  # Default
    
    def predict(self, text: str) -> Optional[str]:
        """Predict intent and generate response using pattern-intent structure"""
        if not self.intents_data:
            return None
            
        try:
            # Step 1: Intent pattern detection
            intent, params = self._detect_intent_pattern(text)
            
            # Step 2: Generate response based on intent pattern
            if intent != 'unknown':
                response = self._generate_pattern_response(intent, params, text)
                if response:
                    logging.info(f"🎯 Pattern matched: {intent}")
                    return response
            
            # Step 3: Fallback to traditional intent matching
            text_lower = text.lower().strip()
            
            # Try exact pattern matching first
            for intent_data in self.intents_data:
                for pattern in intent_data.get('patterns', []):
                    pattern_lower = pattern.lower()
                    if pattern_lower in text_lower or text_lower in pattern_lower:
                        responses = intent_data.get('responses', [])
                        if responses:
                            response = random.choice(responses)
                            logging.info(f"🎯 Exact intent matched: {intent_data.get('tag', 'unknown')}")
                            return response
            
            # Try fuzzy matching with word overlap
            best_match = None
            best_score = 0
            text_words = set(self._tokenize(text))
            
            for intent_data in self.intents_data:
                for pattern in intent_data.get('patterns', []):
                    pattern_words = set(self._tokenize(pattern))
                    if text_words and pattern_words:
                        intersection = len(text_words.intersection(pattern_words))
                        union = len(text_words.union(pattern_words))
                        similarity = intersection / union if union > 0 else 0
                        
                        if similarity > best_score and similarity > 0.4:
                            best_score = similarity
                            best_match = intent_data
            
            if best_match and best_match.get('responses'):
                response = random.choice(best_match.get('responses', []))
                logging.info(f"🎯 Fuzzy intent matched: {best_match.get('tag', 'unknown')} (score: {best_score:.2f})")
                return response
                
            return None
                
        except Exception as e:
            logging.error(f"❌ Prediction failed: {e}")
            return None
    
    def _generate_pattern_response(self, intent: str, params: dict, original_text: str) -> str:
        """Generate response based on intent pattern"""
        pattern_template = self.pattern_responses.get(intent)
        if not pattern_template:
            return None
        
        try:
            # Fill template with parameters
            response = pattern_template
            
            for key, value in params.items():
                if f'{{{key}}}' in response:
                    response = response.replace(f'{{{key}}}', str(value))
            
            # Add intelligent content based on intent
            if intent == 'ask_definition':
                response = self._enhance_definition_response(response, params.get('concept'))
            elif intent == 'compare_concepts':
                response = self._enhance_comparison_response(response, params.get('concept1'), params.get('concept2'))
            elif intent == 'request_code':
                response = self._enhance_code_response(response, params.get('task'), params.get('language'))
            
            return response
            
        except Exception as e:
            logging.error(f"❌ Pattern response generation failed: {e}")
            return None
    
    def _enhance_definition_response(self, response: str, concept: str) -> str:
        """Enhance definition responses with intelligent content"""
        definitions = {
            'Python': "a high-level programming language known for its simplicity and readability, widely used in web development, data science, and automation.",
            'Machine Learning': "a subset of artificial intelligence that enables computers to learn from data without explicit programming, using algorithms to identify patterns and make predictions.",
            'Algorithm': "a step-by-step procedure or formula for solving problems, fundamental to computer science for data processing and calculations.",
            'Data Structure': "a way of organizing and storing data in computers for efficient access and modification, including arrays, lists, trees, and graphs.",
            'Programming': "the process of creating instructions for computers to execute, involving writing code in programming languages to solve problems.",
            'Artificial Intelligence': "computer systems that perform tasks requiring human intelligence, such as visual perception, speech recognition, and decision-making."
        }
        
        if concept in definitions:
            return f"The term '{concept}' means {definitions[concept]}"
        
        return response
    
    def _enhance_comparison_response(self, response: str, concept1: str, concept2: str) -> str:
        """Enhance comparison responses with intelligent content"""
        comparisons = {
            ('CNN', 'RNN'): "that CNNs (Convolutional Neural Networks) process spatial data like images, while RNNs (Recurrent Neural Networks) handle sequential data such as text or time series.",
            ('Python', 'Java'): "that Python is dynamically typed and emphasizes readability, while Java is statically typed and focuses on platform independence through the JVM.",
            ('Supervised Learning', 'Unsupervised Learning'): "that supervised learning uses labeled data for training, while unsupervised learning finds patterns in unlabeled data.",
            ('Array', 'Linked List'): "that arrays provide fast random access but fixed size, while linked lists allow dynamic sizing but require sequential access."
        }
        
        key = (concept1, concept2)
        if key in comparisons:
            return f"The main difference between {concept1} and {concept2} is {comparisons[key]}"
        
        reverse_key = (concept2, concept1)
        if reverse_key in comparisons:
            return f"The main difference between {concept1} and {concept2} is {comparisons[reverse_key]}"
        
        return response
    
    def _enhance_code_response(self, response: str, task: str, language: str) -> str:
        """Enhance code responses with appropriate examples"""
        code_examples = {
            'reverse a list': {
                'python': "my_list = [1, 2, 3]\nreversed_list = my_list[::-1]\nprint(reversed_list)",
                'javascript': "const myArray = [1, 2, 3];\nconst reversedArray = myArray.reverse();\nconsole.log(reversedArray);"
            },
            'calculate factorial': {
                'python': "def factorial(n):\n    if n == 0:\n        return 1\n    else:\n        return n * factorial(n-1)",
                'javascript': "function factorial(n) {\n    if (n === 0) return 1;\n    return n * factorial(n - 1);\n}"
            },
            'hello world': {
                'python': 'print("Hello, World!")',
                'javascript': 'console.log("Hello, World!");',
                'java': 'public class HelloWorld {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}'
            }
        }
        
        if task in code_examples and language in code_examples[task]:
            return f"Here's the {language} code to {task}:\n```{language}\n{code_examples[task][language]}\n```"
        
        return response
    
    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            "loaded": self.is_loaded,
            "input_size": self.input_size,
            "output_size": self.output_size,
            "vocabulary_size": len(self.vocabulary),
            "intents_count": len(self.intents),
            "intents_data_count": len(self.intents_data),
            "pattern_intents": list(self.pattern_responses.keys()),
            "model_path": self.model_path
        }