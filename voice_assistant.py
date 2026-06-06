"""
Voice Assistant Module for EmotionEye OS
Jarvis-like voice interface with command recognition
"""

import pyttsx3
import speech_recognition as sr
import threading
import logging
from datetime import datetime
from queue import Queue

logger = logging.getLogger(__name__)

class VoiceAssistant:
    """Jarvis-like voice assistant"""
    
    def __init__(self):
        # Text-to-speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 0.9)
        
        # Speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Command history
        self.command_history = []
        self.max_history = 100
        
        # Thread-safe command queue
        self.command_queue = Queue()
        self.listening = False
        self.command_thread = None
        
        # Supported commands
        self.commands = {
            'open chrome': 'open_application',
            'open firefox': 'open_application',
            'open vscode': 'open_application',
            'open visual studio code': 'open_application',
            'open notepad': 'open_application',
            'open calculator': 'open_application',
            'shut down': 'shutdown',
            'shutdown': 'shutdown',
            'restart': 'restart',
            'play music': 'play_music',
            'stop music': 'stop_music',
            'pause': 'pause_music',
            'next': 'next_track',
            'previous': 'previous_track',
            'volume up': 'volume_up',
            'volume down': 'volume_down',
            'take screenshot': 'screenshot',
            'screenshot': 'screenshot',
            'search': 'search',
            'search youtube': 'search_youtube',
            'search google': 'search_google',
            'system status': 'system_status',
            'battery': 'battery_status',
            'battery percentage': 'battery_status',
            'open files': 'open_files',
            'file manager': 'open_files',
            'minimize': 'minimize_window',
            'maximize': 'maximize_window',
            'close window': 'close_window',
            'lock screen': 'lock_screen',
            'brightness up': 'brightness_up',
            'brightness down': 'brightness_down',
        }
        
        logger.info("VoiceAssistant initialized")
    
    def speak(self, text, wait=True):
        """Convert text to speech"""
        try:
            self.engine.say(text)
            if wait:
                self.engine.runAndWait()
            logger.info(f"Spoke: {text}")
        except Exception as e:
            logger.error(f"Error in speech synthesis: {e}")
    
    def listen(self, timeout=5):
        """Listen for voice command"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                logger.info("Listening...")
                audio = self.recognizer.listen(source, timeout=timeout)
            
            # Try to recognize speech
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Recognized: {text}")
            return text.lower()
        
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error listening: {e}")
            return None
    
    def match_command(self, text):
        """Match recognized text to command"""
        if not text:
            return None
        
        # Exact match
        if text in self.commands:
            return self.commands[text]
        
        # Partial match
        for command, action in self.commands.items():
            if command in text or text in command:
                return action
        
        return None
    
    def process_command(self, command_text):
        """Process voice command"""
        try:
            command = self.match_command(command_text)
            
            if not command:
                self.speak("Sorry, I didn't understand that command")
                return None
            
            # Log command
            self.command_history.append({
                'timestamp': datetime.now(),
                'text': command_text,
                'action': command
            })
            
            if len(self.command_history) > self.max_history:
                self.command_history.pop(0)
            
            # Add to queue
            self.command_queue.put({
                'action': command,
                'text': command_text,
                'timestamp': datetime.now()
            })
            
            logger.info(f"Command processed: {command}")
            return command
        
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return None
    
    def start_listening_thread(self):
        """Start background listening thread"""
        if self.command_thread and self.command_thread.is_alive():
            logger.warning("Listening thread already running")
            return
        
        self.listening = True
        self.command_thread = threading.Thread(
            target=self._listening_loop,
            daemon=True
        )
        self.command_thread.start()
        logger.info("Listening thread started")
    
    def _listening_loop(self):
        """Background listening loop"""
        while self.listening:
            try:
                command_text = self.listen(timeout=2)
                if command_text:
                    self.process_command(command_text)
            except Exception as e:
                logger.error(f"Error in listening loop: {e}")
    
    def stop_listening(self):
        """Stop background listening"""
        self.listening = False
        if self.command_thread:
            self.command_thread.join(timeout=2)
        logger.info("Listening stopped")
    
    def get_next_command(self, block=False):
        """Get next command from queue"""
        try:
            return self.command_queue.get(block=block, timeout=1)
        except:
            return None
    
    def get_command_history(self):
        """Get command history"""
        return self.command_history.copy()
    
    def __del__(self):
        """Cleanup"""
        self.stop_listening()
        try:
            self.engine.stop()
        except:
            pass
