"""
EmotionEye OS - Main Application
AI Eye Cursor + Emotion Based Computer Control System

Main entry point for the complete system
"""

import cv2
import threading
import logging
import time
import json
from datetime import datetime
from pathlib import Path

from eye_tracking import EyeTracker
from emotion_ai import EmotionDetector
from voice_assistant import VoiceAssistant
from system_control import SystemControl
from dashboard import EmotionEyeDashboard
from utils import setup_logging, create_directories, load_config, save_config, save_screenshot, get_system_info, FPSCounter

# Setup logging
logger = setup_logging()

class EmotionEyeOS:
    """Main EmotionEye OS Application"""
    
    def __init__(self):
        logger.info("=" * 60)
        logger.info("EmotionEye OS - Initializing")
        logger.info("=" * 60)
        
        # Create directories
        create_directories()
        
        # Load configuration
        self.config = load_config()
        
        # Initialize components
        self.eye_tracker = None
        self.emotion_detector = None
        self.voice_assistant = None
        self.system_control = None
        self.dashboard = None
        
        # State
        self.running = False
        self.paused = False
        self.calibration_mode = False
        
        # Webcam
        self.cap = None
        self.webcam_thread = None
        
        # FPS counter
        self.fps_counter = FPSCounter()
        
        # Emotion action tracker
        self.last_emotion_action_time = {}
        self.action_cooldown = 5  # seconds
        
        # Eye tracking state
        self.eye_tracking_enabled = self.config['eye_tracking']['enabled']
        self.emotion_detection_enabled = self.config['emotion_detection']['enabled']
        self.voice_assistant_enabled = self.config['voice_assistant']['enabled']
        
        # Mouse state
        self.last_cursor_pos = (0, 0)
        self.drag_active = False
        self.click_type = None
        
        logger.info("EmotionEye OS initialized successfully")
    
    def initialize_modules(self):
        """Initialize all modules"""
        try:
            logger.info("Initializing modules...")
            
            # Eye Tracker
            if self.eye_tracking_enabled:
                logger.info("Initializing Eye Tracker...")
                self.eye_tracker = EyeTracker(
                    smoothing_factor=self.config['eye_tracking']['smoothing'],
                    screen_width=1920,
                    screen_height=1080
                )
            
            # Emotion Detector
            if self.emotion_detection_enabled:
                logger.info("Initializing Emotion Detector...")
                self.emotion_detector = EmotionDetector()
            
            # System Control
            logger.info("Initializing System Control...")
            self.system_control = SystemControl(screen_width=1920, screen_height=1080)
            
            # Voice Assistant
            if self.voice_assistant_enabled:
                logger.info("Initializing Voice Assistant...")
                self.voice_assistant = VoiceAssistant()
            
            # Dashboard
            logger.info("Initializing Dashboard...")
            self.dashboard = EmotionEyeDashboard(width=1600, height=900)
            
            logger.info("All modules initialized successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error initializing modules: {e}", exc_info=True)
            return False
    
    def initialize_webcam(self):
        """Initialize webcam"""
        try:
            logger.info("Initializing webcam...")
            self.cap = cv2.VideoCapture(0)
            
            # Set webcam properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config['performance']['webcam_width'])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config['performance']['webcam_height'])
            self.cap.set(cv2.CAP_PROP_FPS, self.config['performance']['max_fps'])
            
            if not self.cap.isOpened():
                logger.error("Failed to open webcam")
                return False
            
            logger.info("Webcam initialized successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error initializing webcam: {e}")
            return False
    
    def process_blink_action(self, blink_type):
        """Process blink-based actions"""
        try:
            if blink_type == "single_blink":
                logger.info("Single blink detected - Left click")
                self.system_control.left_click(*self.last_cursor_pos)
                self.click_type = "left_click"
            
            elif blink_type == "double_blink":
                logger.info("Double blink detected - Double click")
                self.system_control.double_click(*self.last_cursor_pos)
                self.click_type = "double_click"
        
        except Exception as e:
            logger.error(f"Error processing blink action: {e}")
    
    def process_emotion_action(self, emotion, confidence):
        """Process emotion-based system actions"""
        try:
            if not self.emotion_detector:
                return
            
            current_time = time.time()
            
            # Check cooldown
            if emotion in self.last_emotion_action_time:
                if current_time - self.last_emotion_action_time[emotion] < self.action_cooldown:
                    return
            
            action = self.emotion_detector.get_emotion_action(emotion)
            
            logger.info(f"Emotion action: {action['action']} - {action['description']}")
            
            # Execute action based on emotion
            if emotion == 'happy':
                self.system_control.open_application('chrome')
                self.system_control.open_url('https://www.youtube.com/results?search_query=relax+music')
            
            elif emotion == 'sad':
                self.system_control.open_url('https://www.youtube.com/results?search_query=motivational+quotes')
            
            elif emotion == 'angry':
                self.system_control.brightness_down()
            
            elif emotion == 'surprise':
                screenshot_path = save_screenshot(self.current_frame)
                logger.info(f"Screenshot saved: {screenshot_path}")
            
            elif emotion == 'fear':
                self.dashboard.update_info("🔴 Alert Mode - High stress detected")
            
            self.last_emotion_action_time[emotion] = current_time
        
        except Exception as e:
            logger.error(f"Error processing emotion action: {e}")
    
    def process_voice_command(self):
        """Process voice commands"""
        try:
            if not self.voice_assistant:
                return
            
            # Get command from queue
            command = self.voice_assistant.get_next_command(block=False)
            
            if not command:
                return
            
            action = command['action']
            logger.info(f"Processing voice command: {action}")
            
            # Execute voice command actions
            if action == 'open_application':
                app_name = command['text'].replace('open ', '')
                self.system_control.open_application(app_name)
            
            elif action == 'shutdown':
                logger.warning("Shutdown command received")
                self.running = False
            
            elif action == 'screenshot':
                save_screenshot(self.current_frame)
            
            elif action == 'search_youtube':
                query = command['text'].replace('search youtube', '').strip()
                self.system_control.search_youtube(query)
            
            elif action == 'system_status':
                stats = self.system_control.get_system_stats()
                self.voice_assistant.speak(f"CPU {stats.get('cpu_percent', 0):.0f}%, RAM {stats.get('memory_percent', 0):.0f}%")
        
        except Exception as e:
            logger.error(f"Error processing voice command: {e}")
    
    def webcam_loop(self):
        """Main webcam processing loop"""
        logger.info("Starting webcam loop")
        self.current_frame = None
        
        while self.running:
            try:
                ret, frame = self.cap.read()
                
                if not ret:
                    logger.warning("Failed to read frame from webcam")
                    continue
                
                self.current_frame = frame
                
                # Flip frame for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Eye tracking
                if self.eye_tracking_enabled and self.eye_tracker:
                    eye_data = self.eye_tracker.process_frame(frame)
                    
                    if eye_data['success']:
                        cursor_pos = eye_data['cursor_pos']
                        
                        if cursor_pos:
                            self.last_cursor_pos = cursor_pos
                            
                            # Move cursor
                            if not self.paused:
                                self.system_control.move_mouse(cursor_pos[0], cursor_pos[1])
                        
                        # Process blink
                        if eye_data['blink_type']:
                            self.process_blink_action(eye_data['blink_type'])
                        
                        # Draw landmarks
                        frame = self.eye_tracker.draw_landmarks(
                            frame,
                            eye_data.get('left_eye'),
                            eye_data.get('right_eye'),
                            cursor_pos
                        )
                
                # Emotion detection
                if self.emotion_detection_enabled and self.emotion_detector:
                    emotion_result = self.emotion_detector.detect_emotion(frame)
                    
                    if emotion_result['face_detected']:
                        emotion = emotion_result['emotion']
                        confidence = emotion_result['confidence']
                        
                        # Update dashboard
                        self.dashboard.update_emotion_status(emotion, confidence)
                        
                        # Process emotion action
                        self.process_emotion_action(emotion, confidence)
                    
                    # Draw emotion info
                    frame = self.emotion_detector.draw_emotion_info(frame, emotion_result)
                
                # Voice command processing
                self.process_voice_command()
                
                # Update dashboard
                fps = self.fps_counter.update()
                system_info = get_system_info()
                self.dashboard.update_performance(
                    fps,
                    system_info['cpu_percent'],
                    system_info['memory_percent'],
                    system_info['battery']
                )
                
                # Update camera feed
                self.dashboard.update_camera_feed(frame)
                
                # FPS control
                time.sleep(1 / self.config['performance']['max_fps'])
            
            except Exception as e:
                logger.error(f"Error in webcam loop: {e}", exc_info=True)
        
        logger.info("Webcam loop ended")
    
    def start(self):
        """Start EmotionEye OS"""
        try:
            logger.info("Starting EmotionEye OS...")
            
            # Initialize modules
            if not self.initialize_modules():
                logger.error("Failed to initialize modules")
                return False
            
            # Initialize webcam
            if not self.initialize_webcam():
                logger.error("Failed to initialize webcam")
                return False
            
            # Start voice assistant
            if self.voice_assistant_enabled and self.voice_assistant:
                self.voice_assistant.start_listening_thread()
                self.voice_assistant.speak("EmotionEye OS started successfully")
            
            # Set running flag
            self.running = True
            
            # Start webcam thread
            self.webcam_thread = threading.Thread(target=self.webcam_loop, daemon=True)
            self.webcam_thread.start()
            
            # Start dashboard
            logger.info("Starting dashboard...")
            self.dashboard.run()
        
        except Exception as e:
            logger.error(f"Error starting EmotionEye OS: {e}", exc_info=True)
            self.stop()
    
    def stop(self):
        """Stop EmotionEye OS"""
        logger.info("Stopping EmotionEye OS...")
        
        self.running = False
        
        # Stop voice assistant
        if self.voice_assistant:
            self.voice_assistant.stop_listening()
        
        # Release webcam
        if self.cap:
            self.cap.release()
        
        # Close dashboard
        if self.dashboard:
            self.dashboard.close()
        
        cv2.destroyAllWindows()
        logger.info("EmotionEye OS stopped")

def print_welcome():
    """Print welcome message"""
    print("\n" + "="*70)
    print("╔" + "═"*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  🤖 EmotionEye OS - AI Eye Cursor + Emotion Control  ".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "═"*68 + "╝")
    print("="*70)
    print("\n📋 FEATURES:")
    print("  ✓ Eye-Controlled Mouse Cursor")
    print("  ✓ Real-time Emotion Detection (7 emotions)")
    print("  ✓ Emotion-Based System Actions")
    print("  ✓ Voice Assistant with Commands")
    print("  ✓ Advanced Eye Tracking")
    print("  ✓ Modern Futuristic Dashboard")
    print("  ✓ System Performance Monitoring")
    print("\n⌨️  KEYBOARD SHORTCUTS:")
    print("  Q       - Quit application")
    print("  P       - Pause/Resume")
    print("  C       - Calibrate")
    print("  S       - Toggle eye tracking")
    print("  E       - Toggle emotion detection")
    print("  V       - Toggle voice assistant")
    print("\n🎯 BLINK CONTROLS:")
    print("  👁️  Single Blink  → Left Click")
    print("  👁️  Double Blink  → Double Click")
    print("  👁️  Long Blink    → Right Click")
    print("\n😊 EMOTION-BASED ACTIONS:")
    print("  😊 Happy    → Open music")
    print("  😔 Sad      → Show motivation")
    print("  😠 Angry    → Lower brightness")
    print("  😲 Surprise → Take screenshot")
    print("  😨 Fear     → Alert mode")
    print("\n🎤 VOICE COMMANDS:")
    print("  'open chrome'  - Open Chrome browser")
    print("  'open vscode'  - Open VS Code")
    print("  'play music'   - Play music")
    print("  'search youtube [query]' - Search YouTube")
    print("  'system status' - Get system info")
    print("  'take screenshot' - Capture screen")
    print("  'shutdown'     - Shutdown system")
    print("\n" + "="*70)
    print("\n✅ Starting EmotionEye OS...\n")

def main():
    """Main entry point"""
    print_welcome()
    
    try:
        app = EmotionEyeOS()
        app.start()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
    finally:
        logger.info("Application terminated")

if __name__ == "__main__":
    main()
