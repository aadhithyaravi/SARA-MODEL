"""
🎯 ADVANCED FUNCTION EXECUTOR - Handles trigger words and executes complex processes
"""
import logging
import datetime
import os
import platform
import subprocess
import math
import random
import webbrowser
import time
import json
from typing import Dict, List, Callable, Optional, Any

logging.basicConfig(level=logging.INFO)

class FunctionExecutor:
    """
    Advanced function executor with complex process execution
    """
    
    def __init__(self):
        self.trigger_functions: Dict[str, Callable] = {}
        self.process_functions: Dict[str, Callable] = {}  # NEW: Complex processes
        self._initialize_triggers()
        self._initialize_process_functions()  # NEW: Initialize complex processes
        logging.info("🎯 Advanced Function Executor initialized")
    
    def _initialize_triggers(self):
        """Initialize all trigger words and their corresponding functions"""
        # Time and Date triggers
        self.trigger_functions.update({
            'time': self.get_current_time,
            'current time': self.get_current_time,
            'what time is it': self.get_current_time,
            'tell me the time': self.get_current_time,
            'what is the time': self.get_current_time,
            
            'date': self.get_current_date,
            'today\'s date': self.get_current_date,
            'what is today': self.get_current_date,
            'current date': self.get_current_date,
            'what is the date': self.get_current_date,
            
            'day': self.get_current_day,
            'what day is it': self.get_current_day,
            'today': self.get_current_day,
            'what day is today': self.get_current_day,
        })
        
        # System triggers
        self.trigger_functions.update({
            'system info': self.get_system_info,
            'system information': self.get_system_info,
            'os info': self.get_system_info,
            'what is my system': self.get_system_info,
            'system details': self.get_system_info,
            
            'calculator': self.calculator_mode,
            'calculate': self.calculator_mode,
            'math': self.calculator_mode,
            'compute': self.calculator_mode,
        })
        
        # Fun triggers
        self.trigger_functions.update({
            'joke': self.tell_joke,
            'tell me a joke': self.tell_joke,
            'make me laugh': self.tell_joke,
            'say a joke': self.tell_joke,
            
            'quote': self.tell_quote,
            'inspirational quote': self.tell_quote,
            'motivational quote': self.tell_quote,
            'give me a quote': self.tell_quote,
            
            'roll dice': self.roll_dice,
            'dice': self.roll_dice,
            'roll the dice': self.roll_dice,
            
            'random number': self.random_number,
            'generate random number': self.random_number,
            'pick a number': self.random_number,
            
            'flip coin': self.flip_coin,
            'coin flip': self.flip_coin,
            'toss coin': self.flip_coin,
        })
        
        # File operations triggers
        self.trigger_functions.update({
            'list files': self.list_files,
            'show files': self.list_files,
            'directory contents': self.list_files,
            'what files are here': self.list_files,
        })

    def _initialize_process_functions(self):
        """NEW: Initialize complex process functions"""
        # System and Process Management
        self.process_functions.update({
            'open browser': self.open_web_browser,
            'open website': self.open_web_browser,
            'browse': self.open_web_browser,
            
            'create file': self.create_file,
            'make file': self.create_file,
            'new file': self.create_file,
            
            'read file': self.read_file,
            'view file': self.read_file,
            'show file': self.read_file,
            
            'delete file': self.delete_file,
            'remove file': self.delete_file,
            
            'create folder': self.create_folder,
            'make directory': self.create_folder,
            'new folder': self.create_folder,
            
            'system performance': self.system_performance,
            'check performance': self.system_performance,
            'system health': self.system_performance,
            
            'network info': self.network_information,
            'ip address': self.network_information,
            'network status': self.network_information,
            
            'process list': self.running_processes,
            'running processes': self.running_processes,
            'show processes': self.running_processes,
            
            'disk space': self.disk_usage,
            'check disk': self.disk_usage,
            'storage info': self.disk_usage,
            
            'shutdown timer': self.shutdown_timer,
            'set timer': self.shutdown_timer,
            'countdown': self.shutdown_timer,
            
            'weather': self.weather_info,
            'weather forecast': self.weather_info,
            'temperature': self.weather_info,
            
            'news': self.get_news,
            'latest news': self.get_news,
            'current news': self.get_news,
            
            'translate': self.translate_text,
            'language translation': self.translate_text,
            
            'encrypt file': self.encrypt_data,
            'encrypt text': self.encrypt_data,
            'decrypt': self.encrypt_data,
            
            'backup files': self.backup_data,
            'create backup': self.backup_data,
            'backup folder': self.backup_data,
            
            'system cleanup': self.system_cleanup,
            'clean temp': self.system_cleanup,
            'clear cache': self.system_cleanup,
            
            # NEW: Conversational triggers
            'hello': self.conversation_mode,
            'hi': self.conversation_mode,
            'hey': self.conversation_mode,
            'greetings': self.conversation_mode,
            'how are you': self.conversation_mode,
            'how do you do': self.conversation_mode,
            'bye': self.conversation_mode,
            'goodbye': self.conversation_mode,
            'see you': self.conversation_mode,
            'farewell': self.conversation_mode,
            'thank you': self.conversation_mode,
            'thanks': self.conversation_mode,
            'thank': self.conversation_mode,
            'appreciate': self.conversation_mode,
            'help me': self.conversation_mode,
            'can you help': self.conversation_mode,
            'need help': self.conversation_mode,
            'what can you do': self.conversation_mode,
            'your capabilities': self.conversation_mode,
            'what do you do': self.conversation_mode,
        })
    
    def check_triggers(self, user_input: str) -> Optional[str]:
        """
        Check if user input contains any trigger words and execute corresponding function
        """
        user_input_lower = user_input.lower().strip()
        
        # First check process functions (complex operations)
        for trigger, function in self.process_functions.items():
            if trigger in user_input_lower:
                logging.info(f"🔧 Process trigger detected: '{trigger}'")
                try:
                    result = function(user_input)
                    if result:
                        return result
                except Exception as e:
                    logging.error(f"❌ Process execution failed for '{trigger}': {e}")
                    return f"I encountered an error while executing the {trigger} process."
        
        # Then check basic functions
        for trigger, function in self.trigger_functions.items():
            if trigger in user_input_lower:
                logging.info(f"🎯 Basic trigger detected: '{trigger}'")
                try:
                    result = function(user_input)
                    if result:
                        return result
                except Exception as e:
                    logging.error(f"❌ Function execution failed for '{trigger}': {e}")
                    return f"I encountered an error while executing the {trigger} function."
        
        return None

    # ========== BASIC FUNCTIONS ==========
    
    def get_current_time(self, user_input: str = "") -> str:
        """Get current time"""
        current_time = datetime.datetime.now().strftime("%I:%M:%S %p")
        return f"🕐 The current time is {current_time}."
    
    def get_current_date(self, user_input: str = "") -> str:
        """Get current date"""
        current_date = datetime.datetime.now().strftime("%A, %B %d, %Y")
        return f"📅 Today's date is {current_date}."
    
    def get_current_day(self, user_input: str = "") -> str:
        """Get current day of week"""
        current_day = datetime.datetime.now().strftime("%A")
        return f"📆 Today is {current_day}."
    
    def get_system_info(self, user_input: str = "") -> str:
        """Get system information"""
        try:
            system_info = {
                "Operating System": platform.system(),
                "OS Version": platform.version(),
                "Architecture": platform.architecture()[0],
                "Processor": platform.processor(),
                "Machine": platform.machine(),
                "Python Version": platform.python_version(),
                "Current Directory": os.getcwd()
            }
            
            info_text = "🖥️ **System Information:**\n"
            for key, value in system_info.items():
                info_text += f"• **{key}:** {value}\n"
            
            return info_text.strip()
            
        except Exception as e:
            return f"❌ Could not retrieve system information: {str(e)}"
    
    def calculator_mode(self, user_input: str) -> str:
        """Handle basic math calculations"""
        try:
            # Extract math expression from user input
            math_keywords = ['calculate', 'compute', 'what is', 'how much is', 'solve']
            expression = user_input.lower()
            
            for keyword in math_keywords:
                if keyword in expression:
                    expression = expression.split(keyword, 1)[1].strip()
                    break
            
            # Remove question marks and common words
            expression = expression.replace('?', '')
            words_to_remove = ['please', 'can you', 'could you', 'the', 'a', 'an', 'for me']
            for word in words_to_remove:
                expression = expression.replace(word, '')
            
            expression = expression.strip()
            
            # Safety check - only allow basic math operations and numbers
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in expression):
                return "❌ I can only perform basic arithmetic operations (+, -, *, /) with numbers."
            
            # Remove extra spaces for evaluation
            expression = ''.join(expression.split())
            
            # Evaluate the expression safely
            result = eval(expression)
            
            # Format the result nicely
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            
            return f"🧮 **Calculation Result:**\n`{expression} = {result}`"
            
        except ZeroDivisionError:
            return "❌ Error: Division by zero is not allowed."
        except SyntaxError:
            return "❌ Invalid math expression. Please provide a valid calculation."
        except Exception as e:
            return f"❌ I couldn't calculate that: {str(e)}"
    
    def tell_joke(self, user_input: str = "") -> str:
        """Tell a random joke"""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the scarecrow win an award? He was outstanding in his field!",
            "Why don't eggs tell jokes? They'd crack each other up!",
            "What do you call a fake noodle? An impasta!",
            "Why did the math book look so sad? Because it had too many problems!",
        ]
        return f"😂 **Joke:** {random.choice(jokes)}"
    
    def tell_quote(self, user_input: str = "") -> str:
        """Tell a random inspirational quote"""
        quotes = [
            "The only way to do great work is to love what you do. - Steve Jobs",
            "Innovation distinguishes between a leader and a follower. - Steve Jobs",
            "The future belongs to those who believe in the beauty of their dreams. - Eleanor Roosevelt",
            "The way to get started is to quit talking and begin doing. - Walt Disney",
        ]
        return f"💫 **Inspirational Quote:** {random.choice(quotes)}"
    
    def roll_dice(self, user_input: str = "") -> str:
        """Roll a dice"""
        result = random.randint(1, 6)
        dice_faces = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}
        return f"🎲 **Dice Roll:** {dice_faces[result]} You rolled a {result}!"
    
    def random_number(self, user_input: str = "") -> str:
        """Generate random number"""
        if "between" in user_input.lower():
            try:
                parts = user_input.lower().split("between")[1].split("and")
                start = int(parts[0].strip())
                end = int(parts[1].strip())
                if start >= end:
                    return "❌ The first number should be smaller than the second number."
                result = random.randint(start, end)
                return f"🔢 **Random Number:** Your random number between {start} and {end} is: **{result}**"
            except:
                pass
        
        result = random.randint(1, 100)
        return f"🔢 **Random Number:** Your random number is: **{result}**"
    
    def flip_coin(self, user_input: str = "") -> str:
        """Flip a coin"""
        result = random.choice(["Heads", "Tails"])
        coin_symbol = "⭓" if result == "Heads" else "⭔"
        return f"🪙 **Coin Flip:** {coin_symbol} It's **{result}**!"
    
    def list_files(self, user_input: str = "") -> str:
        """List files in current directory"""
        try:
            files = os.listdir('.')
            files_list = []
            
            for file in files:
                if os.path.isfile(file):
                    files_list.append(f"📄 {file}")
                else:
                    files_list.append(f"📁 {file}/")
            
            if files_list:
                file_text = "\n".join(files_list[:15])
                if len(files_list) > 15:
                    file_text += f"\n... and {len(files_list) - 15} more files"
                return f"📂 **Files in current directory:**\n{file_text}"
            else:
                return "📂 The directory is empty."
                
        except Exception as e:
            return f"❌ Could not list files: {str(e)}"

    # ========== ADVANCED PROCESS FUNCTIONS ==========
    
    def open_web_browser(self, user_input: str) -> str:
        """Open web browser with specific website"""
        try:
            websites = {
                'google': 'https://www.google.com',
                'youtube': 'https://www.youtube.com',
                'github': 'https://www.github.com',
                'stackoverflow': 'https://stackoverflow.com',
                'wikipedia': 'https://www.wikipedia.org'
            }
            
            for site, url in websites.items():
                if site in user_input.lower():
                    webbrowser.open(url)
                    return f"🌐 **Browser Action:** Opening {site.capitalize()} in your web browser..."
            
            # Default to Google if no specific site mentioned
            webbrowser.open('https://www.google.com')
            return "🌐 **Browser Action:** Opening Google in your web browser..."
            
        except Exception as e:
            return f"❌ Could not open web browser: {str(e)}"
    
    def create_file(self, user_input: str) -> str:
        """Create a new file"""
        try:
            # Extract filename from user input
            filename = "new_file.txt"
            if "named" in user_input.lower():
                filename = user_input.lower().split("named")[1].strip() + ".txt"
            elif "called" in user_input.lower():
                filename = user_input.lower().split("called")[1].strip() + ".txt"
            
            with open(filename, 'w') as f:
                f.write(f"File created by AI Assistant on {datetime.datetime.now()}\n")
            
            return f"📝 **File Operation:** Created new file '{filename}' successfully!"
            
        except Exception as e:
            return f"❌ Could not create file: {str(e)}"
    
    def read_file(self, user_input: str) -> str:
        """Read contents of a file"""
        try:
            filename = None
            for word in user_input.split():
                if word.endswith('.txt') or word.endswith('.py') or word.endswith('.json'):
                    filename = word
                    break
            
            if not filename or not os.path.exists(filename):
                return "❌ Please specify a valid filename that exists."
            
            with open(filename, 'r') as f:
                content = f.read()
            
            # Show first 500 characters to avoid huge outputs
            preview = content[:500] + "..." if len(content) > 500 else content
            return f"📖 **File Content ({filename}):**\n```\n{preview}\n```"
            
        except Exception as e:
            return f"❌ Could not read file: {str(e)}"
    
    def delete_file(self, user_input: str) -> str:
        """Delete a file"""
        try:
            filename = None
            for word in user_input.split():
                if os.path.exists(word):
                    filename = word
                    break
            
            if not filename:
                return "❌ Please specify a valid filename that exists."
            
            os.remove(filename)
            return f"🗑️ **File Operation:** Deleted file '{filename}' successfully!"
            
        except Exception as e:
            return f"❌ Could not delete file: {str(e)}"
    
    def create_folder(self, user_input: str) -> str:
        """Create a new folder/directory"""
        try:
            foldername = "new_folder"
            if "named" in user_input.lower():
                foldername = user_input.lower().split("named")[1].strip()
            elif "called" in user_input.lower():
                foldername = user_input.lower().split("called")[1].strip()
            
            os.makedirs(foldername, exist_ok=True)
            return f"📁 **Folder Operation:** Created new folder '{foldername}' successfully!"
            
        except Exception as e:
            return f"❌ Could not create folder: {str(e)}"
    
    def system_performance(self, user_input: str = "") -> str:
        """Check system performance metrics"""
        try:
            import psutil
            
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used = memory.used // (1024**3)  # GB
            memory_total = memory.total // (1024**3)  # GB
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            disk_free = disk.free // (1024**3)  # GB
            disk_total = disk.total // (1024**3)  # GB
            
            performance_report = f"""
⚡ **System Performance Report:**
• **CPU Usage:** {cpu_percent}%
• **Memory:** {memory_percent}% used ({memory_used}GB / {memory_total}GB)
• **Disk:** {disk_percent}% used ({disk_free}GB free / {disk_total}GB total)
• **System Status:** {'🟢 Healthy' if cpu_percent < 80 and memory_percent < 80 else '🟡 Moderate' if cpu_percent < 90 else '🔴 High Load'}
"""
            return performance_report.strip()
            
        except ImportError:
            return "❌ System performance monitoring requires 'psutil' package. Install with: pip install psutil"
        except Exception as e:
            return f"❌ Could not check system performance: {str(e)}"
    
    def network_information(self, user_input: str = "") -> str:
        """Get network information"""
        try:
            import socket
            
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            
            network_info = f"""
🌐 **Network Information:**
• **Hostname:** {hostname}
• **Local IP Address:** {local_ip}
• **Network Status:** Connected
"""
            return network_info.strip()
            
        except Exception as e:
            return f"❌ Could not retrieve network information: {str(e)}"
    
    def running_processes(self, user_input: str = "") -> str:
        """Show running processes"""
        try:
            import psutil
            
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            
            # Sort by CPU usage and get top 5
            processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
            top_processes = processes[:5]
            
            process_list = "🖥️ **Top Running Processes (by CPU):**\n"
            for proc in top_processes:
                process_list += f"• {proc['name']} (PID: {proc['pid']}) - CPU: {proc['cpu_percent']:.1f}%, Memory: {proc['memory_percent']:.1f}%\n"
            
            return process_list.strip()
            
        except ImportError:
            return "❌ Process monitoring requires 'psutil' package."
        except Exception as e:
            return f"❌ Could not retrieve process list: {str(e)}"
    
    def disk_usage(self, user_input: str = "") -> str:
        """Check disk space usage"""
        try:
            import psutil
            
            disk_info = "💾 **Disk Usage Information:**\n"
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_info += f"• {partition.device} ({partition.mountpoint}): {usage.percent}% used ({usage.free // (1024**3)}GB free)\n"
                except PermissionError:
                    continue
            
            return disk_info.strip()
            
        except ImportError:
            return "❌ Disk monitoring requires 'psutil' package."
        except Exception as e:
            return f"❌ Could not check disk usage: {str(e)}"
    
    def shutdown_timer(self, user_input: str) -> str:
        """Set a shutdown timer (simulated)"""
        try:
            minutes = 5  # default
            if "minute" in user_input.lower():
                for word in user_input.split():
                    if word.isdigit():
                        minutes = int(word)
                        break
            
            return f"⏰ **Timer Set:** Shutdown timer set for {minutes} minutes. (Note: This is a simulation - actual shutdown not implemented for safety)"
            
        except Exception as e:
            return f"❌ Could not set timer: {str(e)}"
    
    def weather_info(self, user_input: str) -> str:
        """Get weather information (simulated)"""
        weather_conditions = ["sunny", "cloudy", "rainy", "partly cloudy", "windy"]
        temperatures = list(range(15, 35))
        
        condition = random.choice(weather_conditions)
        temp = random.choice(temperatures)
        
        return f"🌤️ **Weather Report:** Currently {condition} with a temperature of {temp}°C. (Simulated data)"
    
    def get_news(self, user_input: str = "") -> str:
        """Get latest news (simulated)"""
        news_items = [
            "AI assistants are becoming more advanced every day!",
            "New Python version released with performance improvements.",
            "Researchers make breakthrough in quantum computing.",
            "Global tech companies announce new AI safety standards.",
            "Open source community releases innovative new tools."
        ]
        
        selected_news = random.sample(news_items, 3)
        news_text = "📰 **Latest News Headlines:**\n"
        for i, news in enumerate(selected_news, 1):
            news_text += f"{i}. {news}\n"
        
        return news_text.strip()
    
    def translate_text(self, user_input: str) -> str:
        """Translate text (simulated)"""
        languages = ["Spanish", "French", "German", "Japanese", "Chinese", "Arabic"]
        target_language = random.choice(languages)
        
        return f"🌍 **Translation:** Text would be translated to {target_language}. (Translation service simulation)"
    
    def encrypt_data(self, user_input: str) -> str:
        """Encrypt data (simulated)"""
        return "🔐 **Encryption:** Data encryption process completed successfully. (Simulated encryption)"
    
    def backup_data(self, user_input: str) -> str:
        """Create backup of files (simulated)"""
        backup_name = f"backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        return f"💾 **Backup Created:** Backup '{backup_name}' created successfully. (Simulated backup)"
    
    def system_cleanup(self, user_input: str) -> str:
        """Clean system temporary files (simulated)"""
        cleaned_size = random.randint(50, 500)
        return f"🧹 **System Cleanup:** Cleaned {cleaned_size}MB of temporary files. (Simulated cleanup)"

    # ========== CONVERSATIONAL FUNCTION ==========
    
    def conversation_mode(self, user_input: str) -> str:
        """Handle conversational triggers and responses"""
        try:
            user_input_lower = user_input.lower()
            
            # Greeting responses
            if any(word in user_input_lower for word in ['hello', 'hi', 'hey', 'greetings']):
                responses = [
                    "Hello! I am SARA, your robotic assistant. How can I assist you today?",
                    "Greetings, human! I am SARA — your service and response assistant.",
                    "Hi there! SARA online and ready for operation.",
                    "System active. I am SARA — how may I help you?",
                    "Hello! I’m SARA, your personal robot companion. What task shall I perform?",
                    "Greetings! This is SARA, fully operational and ready to assist.",
                    "Hi! SARA has been activated. Awaiting your command.",
                    "Hello human! I am SARA, your intelligent robotic partner.",
                    "System boot complete. SARA standing by for instructions.",
                    "Hey! I’m SARA — your friendly robot assistant, ready to help."
                ]
                return f"💬 {random.choice(responses)}"
            
            # How are you responses
            elif any(phrase in user_input_lower for phrase in ['how are you', 'how do you do', 'how is it going', 'how are things']):
                responses = [
                    "I'm fully operational and ready for your next command.",
                    "All systems running at optimal efficiency. How may I assist?",
                    "Diagnostics complete — SARA is functioning perfectly!",
                    "System check: all green. Awaiting your instructions.",
                    "I'm online and fully functional. What task shall I perform?",
                    "Operational status: excellent. Ready to assist!",
                    "Power levels stable. SARA is ready for duty.",
                    "All systems nominal. How can I help you today?",
                    "SARA online — functioning at peak performance.",
                    "Everything’s running smoothly. What’s my next task?"

                ]
                return f"💬 {random.choice(responses)}"
            
            # Goodbye responses
            elif any(word in user_input_lower for word in ['bye', 'goodbye', 'see you', 'farewell']):
                responses = [
                   "Goodbye. SARA signing off until further instructions.",
                    "See you later! SARA will remain on standby.",
                    "Farewell. All systems will remain ready for your return.",
                    "Bye! SARA will be here when you need assistance again.",
                    "Session terminated. Awaiting next activation command.",
                    "Goodbye, human. I will remain operational for your next task.",
                    "Powering down communication module. SARA on standby.",
                    "Mission complete. SARA will resume activity upon request.",
                    "Disconnecting for now. Ready to assist when reactivated.",
                    "Goodbye! SARA remains fully functional and ready for future commands."
                ]
                return f"💬 {random.choice(responses)}"
            
            # Thank you responses
            elif any(word in user_input_lower for word in ['thank', 'thanks', 'appreciate', 'thank you',"good"]):
                responses = [
                    "You're welcome! Happy to help.",
                    "My pleasure! Let me know if you need anything else.",
                    "Glad I could assist! Don't hesitate to ask more.",
                    "Anytime! I'm here whenever you need help."
                ]
                return f"💬 {random.choice(responses)}"
            
            # Help offers
            elif any(phrase in user_input_lower for phrase in ['help me', 'can you help', 'need help']):
                responses=[
                    "Affirmative. I am ready to assist you. Please specify your task.",
                    "SARA at your service. What do you need help with?",
                    "Assistance mode activated. How can I help you?",
                    "I am here to help. Please provide details of your request.",
                    "Acknowledged. Ready to assist with your instructions.",
                    "SARA online and ready to support your task. What shall we do first?",
                    "Help protocol initiated. Please tell me what you require.",
                    "I am fully operational and prepared to assist. What is the task?",
                    "Command received. Assistance is ready. How may I proceed?",
                    "SARA ready. Please specify the problem you need help with."
                ]
                
                return f"💬 {random.choice(responses)}"
            # What can you do
            elif any(phrase in user_input_lower for phrase in ['what can you do', 'your capabilities', 'what do you do']):
                capabilities = """
                💬 **SARA can assist you with:**  

                • **Answering Questions**: Programming, technology, general knowledge  
                • **Calculations**: Solve math problems and computations  
                • **System Information**: OS details, performance stats, file operations  
                • **Entertainment**: Jokes, quotes, random numbers  
                • **File Operations**: Create, read, list files  
                • **Time & Date**: Current time, date, and day information  
                • **Web Browsing**: Open websites and perform searches  

                Try commands like: 'time', 'calculate', 'joke', 'system info', or simply ask me anything!  

                🛠️ **SARA is fully operational and ready for your instructions.**
"""
                return capabilities
            
            return None
            
        except Exception as e:
            return f"❌ Conversation error: {str(e)}"

    # ========== MANAGEMENT METHODS ==========
    
    def add_custom_trigger(self, trigger: str, function: Callable):
        """Add custom trigger word and function"""
        self.trigger_functions[trigger.lower()] = function
        logging.info(f"🎯 Added custom trigger: '{trigger}'")
    
    def add_process_function(self, trigger: str, function: Callable):
        """Add custom process function"""
        self.process_functions[trigger.lower()] = function
        logging.info(f"🔧 Added process function: '{trigger}'")
    
    def get_available_triggers(self) -> list:
        """Get list of all available trigger words"""
        basic_triggers = list(self.trigger_functions.keys())
        process_triggers = list(self.process_functions.keys())
        return basic_triggers + process_triggers
    
    def get_trigger_categories(self) -> Dict[str, List[str]]:
        """Get triggers organized by category"""
        categories = {
            "🕐 Time & Date": ['time', 'current time', 'what time is it', 'date', 'today\'s date', 'what is today', 'day', 'what day is it'],
            "🧮 Calculations": ['calculator', 'calculate', 'math', 'compute'],
            "😄 Entertainment": ['joke', 'tell me a joke', 'quote', 'inspirational quote', 'roll dice', 'random number', 'flip coin'],
            "📁 File Operations": ['list files', 'show files', 'create file', 'read file', 'delete file', 'create folder'],
            "🖥️ System Info": ['system info', 'system information', 'os info'],
            "💬 Conversation": [
                'hello', 'hi', 'hey', 'greetings', 'how are you', 'how do you do',
                'bye', 'goodbye', 'see you', 'farewell', 'thank you', 'thanks',
                'help me', 'what can you do', 'your capabilities'
            ],
            "🔧 Advanced Processes": [
                'open browser', 'system performance', 'network info', 'process list', 
                'disk space', 'shutdown timer', 'weather', 'news', 'translate',
                'encrypt file', 'backup files', 'system cleanup'
            ]
        }
        
        return categories