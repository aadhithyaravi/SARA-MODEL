#!/usr/bin/env python3
"""
🧪 MANUAL TESTER SCRIPT - Comprehensive testing for AI Talkback System
Tests all trigger words, functions, and sample inputs automatically
"""

import os
import sys
import time
import logging
from typing import List, Dict, Tuple

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model_loader import ModelLoader
from assistant import AIAssistant
from generator import HybridGenerator
from spelling_corrector import AdvancedSpellingCorrector
from function_executor import FunctionExecutor
from trainer import ModelTrainer

# Configure logging for testing
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - TESTER - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tester.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class ManualTester:
    """
    Comprehensive tester for AI Talkback System
    """
    
    def __init__(self):
        self.assistant = None
        self.test_results = {
            'passed': 0,
            'failed': 0,
            'skipped': 0,
            'total': 0
        }
        self.initialize_system()
    
    def initialize_system(self):
        """Initialize the AI system for testing"""
        logging.info("🚀 Initializing AI System for Testing...")
        
        try:
            # Create necessary directories
            os.makedirs("data", exist_ok=True)
            os.makedirs("models", exist_ok=True)
            
            # Initialize model loader
            model_loader = ModelLoader("models/Prodigy_model.pth")
            
            # Initialize core components
            generator = HybridGenerator()
            spelling_corrector = AdvancedSpellingCorrector()
            function_executor = FunctionExecutor()
            trainer = ModelTrainer()
            
            # Initialize assistant with all components
            self.assistant = AIAssistant("test_memory.json", model_loader)
            self.assistant.generator = generator
            self.assistant.spelling_corrector = spelling_corrector
            self.assistant.function_executor = function_executor
            self.assistant.trainer = trainer
            
            logging.info("✅ AI System initialized successfully for testing")
            
        except Exception as e:
            logging.error(f"❌ System initialization failed: {e}")
            raise
    
    def run_single_test(self, test_name: str, query: str, expected_keywords: List[str] = None) -> bool:
        """
        Run a single test case
        """
        self.test_results['total'] += 1
        
        try:
            logging.info(f"🧪 Testing: '{query}'")
            print(f"\n{'='*60}")
            print(f"🧪 TEST: {test_name}")
            print(f"💬 INPUT: {query}")
            print(f"{'-'*60}")
            
            # Process the query
            start_time = time.time()
            response = self.assistant.process_query(query)
            response_time = time.time() - start_time
            
            print(f"🤖 RESPONSE: {response}")
            print(f"⏱️  Response Time: {response_time:.2f}s")
            
            # Validate response
            if not response or len(response.strip()) < 2:
                print("❌ FAIL: Empty or invalid response")
                self.test_results['failed'] += 1
                return False
            
            # Check for expected keywords if provided
            if expected_keywords:
                found_keywords = [kw for kw in expected_keywords if kw.lower() in response.lower()]
                if not found_keywords:
                    print(f"❌ FAIL: Expected keywords {expected_keywords} not found in response")
                    self.test_results['failed'] += 1
                    return False
                else:
                    print(f"✅ Found expected keywords: {found_keywords}")
            
            # Check for error indicators
            error_indicators = ['❌', 'error', 'failed', 'cannot', 'unable', 'sorry']
            if any(indicator in response.lower() for indicator in error_indicators):
                print("⚠️  WARNING: Response contains error indicators")
                # Don't fail for warnings, just note them
            
            print("✅ PASS: Test completed successfully")
            self.test_results['passed'] += 1
            return True
            
        except Exception as e:
            logging.error(f"❌ Test '{test_name}' failed with exception: {e}")
            print(f"❌ FAIL: Test crashed with exception: {e}")
            self.test_results['failed'] += 1
            return False
    
    def run_category_tests(self, category_name: str, tests: List[Tuple[str, str, List[str]]]):
        """
        Run a category of tests
        """
        print(f"\n{'#'*80}")
        print(f"📋 TESTING CATEGORY: {category_name}")
        print(f"{'#'*80}")
        
        category_passed = 0
        category_total = len(tests)
        
        for test_name, query, expected_keywords in tests:
            if self.run_single_test(test_name, query, expected_keywords):
                category_passed += 1
        
        print(f"\n📊 {category_name} Results: {category_passed}/{category_total} passed")
        return category_passed, category_total
    
    def run_comprehensive_tests(self):
        """
        Run comprehensive tests across all categories
        """
        logging.info("Starting comprehensive testing...")
        
        # Define test categories
        test_categories = {
            "⏰ Time & Date": [
                ("Current Time", "what time is it", ["time"]),
                ("Current Date", "what is today's date", ["date"]),
                ("Current Day", "what day is it", ["day"]),
                ("Time Short", "time", ["time"]),
                ("Date Short", "date", ["date"])
            ],
            
            "🧮 Calculations": [
                ("Simple Addition", "calculate 2 + 2", ["4"]),
                ("Complex Math", "what is 15 * 3 + 2", ["47"]),
                ("Parentheses", "compute (10 + 5) * 2", ["30"]),
                ("Division", "how much is 100 / 4", ["25"]),
                ("Decimal Math", "calculate 3.14 * 10", ["31.4"])
            ],
            
            "💬 Conversation": [
                ("Greeting Hello", "hello", ["hello", "hi"]),
                ("Greeting Hi", "hi there", ["hello", "hi"]),
                ("How Are You", "how are you", ["well", "great"]),
                ("Thank You", "thank you", ["welcome", "pleasure"]),
                ("Goodbye", "goodbye", ["bye", "see you"]),
                ("Help Request", "help me", ["help", "assist"]),
                ("Capabilities", "what can you do", ["help", "assist"])
            ],
            
            "😄 Entertainment": [
                ("Tell Joke", "tell me a joke", ["joke", "why"]),
                ("Inspirational Quote", "inspirational quote", ["quote", "work"]),
                ("Roll Dice", "roll dice", ["dice", "rolled"]),
                ("Random Number", "random number", ["random", "number"]),
                ("Flip Coin", "flip coin", ["coin", "heads", "tails"])
            ],
            
            "🖥️ System Information": [
                ("System Info", "system info", ["system", "information"]),
                ("OS Info", "os info", ["operating", "system"]),
                ("System Details", "system details", ["system", "information"])
            ],
            
            "📁 File Operations": [
                ("List Files", "list files", ["files", "directory"]),
                ("Show Files", "show files", ["files", "directory"]),
                ("Create File", "create file", ["file", "created"]),
                ("Create Folder", "create folder", ["folder", "created"])
            ],
            
            "🌐 Web & Advanced": [
                ("Open Browser", "open browser", ["browser", "opening"]),
                ("Weather Info", "weather", ["weather", "temperature"]),
                ("Latest News", "news", ["news", "headlines"]),
                ("Shutdown Timer", "shutdown timer 5", ["timer", "minutes"])
            ],
            
            "🧠 Knowledge & Technical": [
                ("Python Definition", "what is python", ["python", "programming"]),
                ("Machine Learning", "what is machine learning", ["machine", "learning"]),
                ("Programming Definition", "what is programming", ["programming", "code"]),
                ("Algorithms", "explain algorithms", ["algorithms", "step"]),
                ("Data Structures", "what are data structures", ["data", "structures"])
            ],
            
            "🔤 Spelling Correction": [
                ("Common Typo", "wat is python", ["python"]),
                ("Misspelled Calculate", "calclate 2+2", ["4"]),
                ("System Typo", "sytem infomation", ["system"]),
                ("Multiple Errors", "whn is teh time", ["time"])
            ],
            
            "🎬 Entertainment Content": [
                ("Movie Suggestion", "suggest a movie", ["movie", "recommend"]),
                ("Film Recommendation", "recommend a film", ["film", "recommend"]),
                ("What to Watch", "what movie should I watch", ["movie", "watch"])
            ]
        }
        
        # Run all test categories
        total_passed = 0
        total_tests = 0
        
        for category_name, tests in test_categories.items():
            passed, total = self.run_category_tests(category_name, tests)
            total_passed += passed
            total_tests += total
            time.sleep(1)  # Brief pause between categories
        
        # Print final results
        self.print_final_results(total_passed, total_tests)
        
        return total_passed, total_tests
    
    def print_final_results(self, passed: int, total: int):
        """
        Print comprehensive test results
        """
        print(f"\n{'#'*80}")
        print("🎯 COMPREHENSIVE TEST RESULTS")
        print(f"{'#'*80}")
        
        success_rate = (passed / total) * 100 if total > 0 else 0
        
        print(f"📊 TOTAL TESTS: {total}")
        print(f"✅ PASSED: {passed}")
        print(f"❌ FAILED: {total - passed}")
        print(f"🎯 SUCCESS RATE: {success_rate:.1f}%")
        
        # Performance metrics
        stats = self.assistant.get_conversation_stats()
        print(f"\n📈 SYSTEM STATISTICS:")
        print(f"   Memory Responses: {stats['memory_responses']}")
        print(f"   Model Loaded: {stats['model_loaded']}")
        print(f"   Spelling Correction: {stats['spelling_corrector']}")
        print(f"   Function Execution: {stats['function_executor']}")
        
        # Grade the system
        if success_rate >= 90:
            grade = "A+ 🏆"
        elif success_rate >= 80:
            grade = "A 👍"
        elif success_rate >= 70:
            grade = "B 📚"
        elif success_rate >= 60:
            grade = "C ⚠️"
        else:
            grade = "D ❌"
        
        print(f"\n🏅 SYSTEM GRADE: {grade}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        if success_rate < 70:
            print("   • Check model loading and intents configuration")
            print("   • Verify function executor triggers")
            print("   • Review error logs in tester.log")
        elif success_rate < 85:
            print("   • Some functions may need optimization")
            print("   • Consider adding more training data")
        else:
            print("   • System is performing excellently!")
            print("   • Consider adding more advanced features")
    
    def test_specific_queries(self, queries: List[str]):
        """
        Test specific custom queries
        """
        print(f"\n{'#'*80}")
        print("🔧 CUSTOM QUERY TESTING")
        print(f"{'#'*80}")
        
        for i, query in enumerate(queries, 1):
            self.run_single_test(f"Custom Query {i}", query)
    
    def stress_test(self, num_queries: int = 20):
        """
        Run stress test with rapid queries
        """
        print(f"\n{'#'*80}")
        print("⚡ STRESS TESTING")
        print(f"{'#'*80}")
        
        test_queries = [
            "hello", "time", "calculate 2+2", "joke", "system info",
            "what is python", "thank you", "date", "random number",
            "list files", "how are you", "quote", "roll dice"
        ]
        
        start_time = time.time()
        
        for i in range(num_queries):
            query = test_queries[i % len(test_queries)]
            self.run_single_test(f"Stress Test {i+1}", query)
        
        total_time = time.time() - start_time
        avg_time = total_time / num_queries
        
        print(f"\n⚡ STRESS TEST RESULTS:")
        print(f"   Total Queries: {num_queries}")
        print(f"   Total Time: {total_time:.2f}s")
        print(f"   Average Time per Query: {avg_time:.2f}s")
        print(f"   Queries per Second: {num_queries/total_time:.2f}")

def main():
    """
    Main testing function with menu options
    """
    print("🧪 AI Talkback System - Manual Tester")
    print("=" * 50)
    
    try:
        tester = ManualTester()
        
        while True:
            print("\n📋 TESTING OPTIONS:")
            print("1. Run Comprehensive Tests (All Categories)")
            print("2. Run Specific Category Tests")
            print("3. Test Custom Queries")
            print("4. Stress Test (Performance)")
            print("5. System Information")
            print("6. Exit")
            
            choice = input("\nEnter your choice (1-6): ").strip()
            
            if choice == '1':
                print("\n🚀 Starting comprehensive testing...")
                tester.run_comprehensive_tests()
                
            elif choice == '2':
                print("\n📊 Available Categories:")
                categories = ["Time & Date", "Calculations", "Conversation", "Entertainment", 
                             "System Info", "File Operations", "Web & Advanced", "Knowledge", 
                             "Spelling Correction", "Entertainment Content"]
                for i, cat in enumerate(categories, 1):
                    print(f"   {i}. {cat}")
                
                cat_choice = input("\nEnter category number: ").strip()
                # Implementation for specific category testing
                print("Specific category testing would be implemented here")
                
            elif choice == '3':
                print("\n🔧 Custom Query Testing")
                queries = []
                while True:
                    query = input("Enter query (or 'done' to finish): ").strip()
                    if query.lower() == 'done':
                        break
                    if query:
                        queries.append(query)
                
                if queries:
                    tester.test_specific_queries(queries)
                else:
                    print("No queries provided.")
                    
            elif choice == '4':
                num = input("Enter number of stress test queries (default 20): ").strip()
                try:
                    num_queries = int(num) if num else 20
                    tester.stress_test(num_queries)
                except ValueError:
                    print("Invalid number. Using default 20.")
                    tester.stress_test(20)
                    
            elif choice == '5':
                stats = tester.assistant.get_conversation_stats()
                print(f"\n📊 SYSTEM INFORMATION:")
                for key, value in stats.items():
                    print(f"   {key}: {value}")
                    
            elif choice == '6':
                print("👋 Exiting tester. Goodbye!")
                break
                
            else:
                print("❌ Invalid choice. Please enter 1-6.")
                
            input("\nPress Enter to continue...")
            
    except Exception as e:
        logging.error(f"Tester failed to start: {e}")
        print(f"❌ Tester initialization failed: {e}")

if __name__ == "__main__":
    main()