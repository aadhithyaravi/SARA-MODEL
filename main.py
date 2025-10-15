"""
🏠 MAIN CHAT INTERFACE - Enhanced with spelling correction and high accuracy
"""
import os
import json
import logging
from datetime import datetime
import sys

# Add current directory to path for module imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model_loader import ModelLoader
from assistant import AIAssistant
from generator import HybridGenerator
from spelling_corrector import AdvancedSpellingCorrector
from function_executor import FunctionExecutor
from trainer import ModelTrainer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_talkback.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    """Print application banner"""
    banner = """
    🧠 AI TALKBACK SYSTEM - HIGH ACCURACY
    =====================================
    🤖 Prodigy Pattern-Intent Architecture
    🔤 Advanced Spelling Correction
    🎯 Trigger Word Execution
    💾 Local Knowledge Base
    
    Type 'quit' to exit, 'help' for commands
    """
    print(banner)

def print_help():
    """Print help information"""
    help_text = """
    🤖 AVAILABLE COMMANDS:
    
    • Ask any question - Get accurate AI-generated responses
    • 'time' - Get current time
    • 'date' - Get current date
    • 'calculate' - Perform math calculations
    • 'joke' - Tell a random joke
    • 'quote' - Share inspirational quote
    • 'system info' - Show system information
    
    🎯 TRIGGER WORDS:
    • Time/Date: time, date, today, current time
    • Calculations: calculate, compute, math
    • Fun: joke, quote, random number, roll dice
    • System: system info, os info
    
    🔤 FEATURES:
    • Automatic spelling correction
    • Pattern-intent matching
    • High accuracy responses
    • Function execution
    """
    print(help_text)

def initialize_system():
    """Initialize all system components"""
    logging.info("🚀 Initializing High-Accuracy AI Talkback System...")
    
    # Create necessary directories
    os.makedirs("data", exist_ok=True)
    os.makedirs("models", exist_ok=True)
    
    # Initialize model loader
    model_loader = ModelLoader("models/Prodigy_model.pth")
    
    # Initialize core components
    generator = HybridGenerator()
    spelling_corrector = AdvancedSpellingCorrector()  # NEW
    function_executor = FunctionExecutor()
    trainer = ModelTrainer()
    
    # Initialize assistant with all components
    assistant = AIAssistant("memory.json", model_loader)
    assistant.generator = generator
    assistant.spelling_corrector = spelling_corrector  # NEW
    assistant.function_executor = function_executor
    assistant.trainer = trainer
    
    logging.info("✅ High-accuracy system initialization complete")
    return assistant

def handle_feedback(assistant, last_query: str, last_response: str):
    """Handle user feedback for reinforcement learning"""
    if not last_query:
        print("❌ No previous interaction to provide feedback on.")
        return
    
    print(f"\n📝 Last response: {last_response}")
    
    while True:
        feedback = input("\nWas this response helpful? (y/n/skip): ").strip().lower()
        
        if feedback in ['y', 'yes']:
            assistant.provide_feedback(last_query, last_response, True)
            print("✅ Thanks for the positive feedback! This helps me improve.")
            break
        elif feedback in ['n', 'no']:
            assistant.provide_feedback(last_query, last_response, False)
            print("✅ Thanks for the feedback. I'll work to improve future responses.")
            break
        elif feedback in ['s', 'skip']:
            print("⏭️ Feedback skipped.")
            break
        else:
            print("❌ Please enter 'y' for yes, 'n' for no, or 's' to skip.")

def show_detailed_stats(assistant):
    """Show detailed system statistics"""
    stats = assistant.get_conversation_stats()
    model_info = assistant.model_loader.get_model_info() if assistant.model_loader else {}
    
    print(f"\n📊 SYSTEM STATISTICS:")
    print(f"   Conversation exchanges: {stats['total_exchanges']}")
    print(f"   Memory responses: {stats['memory_responses']}")
    print(f"   Model loaded: {model_info.get('loaded', False)}")
    print(f"   Spelling correction: {stats['spelling_corrector']}")
    print(f"   Function execution: {stats['function_executor']}")
    
    if model_info.get('pattern_intents'):
        print(f"   Pattern intents: {', '.join(model_info['pattern_intents'])}")

def main():
    """Main chat loop"""
    clear_screen()
    print_banner()
    
    # Initialize system
    try:
        assistant = initialize_system()
        model_info = assistant.model_loader.get_model_info() if assistant.model_loader else {}
        
        mode = "Prodigy Model" if model_info.get("loaded", False) else "Pattern-Intent"
        print(f"✅ System ready in {mode} mode!\n")
        
    except Exception as e:
        print(f"❌ System initialization failed: {e}")
        return
    
    conversation_active = True
    last_query = None
    last_response = None
    
    print("💬 You can start chatting now. Type 'help' for commands.\n")
    
    while conversation_active:
        try:
            # Get user input
            user_input = input("💬 You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() == 'quit':
                print("\n👋 Thank you for using High-Accuracy AI Talkback System. Goodbye!")
                break
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'stats':
                show_detailed_stats(assistant)
                continue
            
            elif user_input.lower() == 'model':
                if assistant.model_loader:
                    model_info = assistant.model_loader.get_model_info()
                    print(f"\n🔧 MODEL INFORMATION:")
                    print(f"   Status: {'Loaded' if model_info['loaded'] else 'Not loaded'}")
                    print(f"   Pattern Intents: {len(model_info.get('pattern_intents', []))}")
                    print(f"   Vocabulary: {model_info.get('vocabulary_size', 0)} words")
                    print(f"   Intents: {model_info.get('intents_count', 0)} categories")
                else:
                    print("❌ Model loader not available")
                continue
            
            elif user_input.lower() == 'memory':
                stats = assistant.get_conversation_stats()
                print(f"\n💾 MEMORY STATUS:")
                print(f"   Learned responses: {stats['memory_responses']}")
                
                # Show sample entries
                sample_learned = list(assistant.memory.get("learned_responses", {}).keys())[:5]
                if sample_learned:
                    print(f"   Sample: {', '.join(sample_learned)}")
                continue
            
            elif user_input.lower() == 'feedback':
                handle_feedback(assistant, last_query, last_response)
                continue
            
            elif user_input.lower() == 'triggers':
                if assistant.function_executor:
                    triggers = assistant.function_executor.get_available_triggers()
                    print(f"\n🎯 AVAILABLE TRIGGERS:")
                    for i, trigger in enumerate(triggers[:10], 1):
                        print(f"   {i}. {trigger}")
                    if len(triggers) > 10:
                        print(f"   ... and {len(triggers) - 10} more")
                continue
            
            # Process user query
            last_query = user_input
            print("🤖 AI: Thinking...", end='\r')
            
            # Process query through assistant
            response = assistant.process_query(user_input)
            last_response = response
            
            # Display response
            print(f"🤖 AI: {response}")
            
            print()  # Empty line for readability
            
        except KeyboardInterrupt:
            print("\n\n🛑 Interrupted by user")
            break
        except Exception as e:
            logging.error(f"Error in main loop: {e}")
            print("❌ Sorry, I encountered an error. Please try again.")
    
    # Save memory before exit
    try:
        assistant.save_memory()
        print("💾 Memory saved successfully")
    except Exception as e:
        print(f"⚠️ Could not save memory: {e}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.error(f"Application failed to start: {e}")
        print(f"❌ Fatal error: {e}")
        print("Please check the log file for details.")