"""
Utility functions for EmotionEye OS
Handles logging, file operations, and helper functions
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path

# Setup logging
def setup_logging():
    """Initialize logging system"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / f"emotion_eye_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

def create_directories():
    """Create necessary project directories"""
    directories = [
        "logs",
        "screenshots",
        "models",
        "config",
        "assets",
        "cache"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        logger.info(f"Directory created/verified: {directory}")

def load_config(config_file="config/settings.json"):
    """Load configuration file"""
    try:
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"Error loading config: {e}")
    
    return get_default_config()

def get_default_config():
    """Return default configuration"""
    return {
        "eye_tracking": {
            "enabled": True,
            "smoothing": 0.7,
            "confidence_threshold": 0.5
        },
        "emotion_detection": {
            "enabled": True,
            "update_interval": 0.5
        },
        "voice_assistant": {
            "enabled": True,
            "language": "en-US"
        },
        "ui": {
            "theme": "dark",
            "fps_display": True,
            "animations": True
        },
        "performance": {
            "max_fps": 30,
            "webcam_width": 640,
            "webcam_height": 480
        }
    }

def save_config(config, config_file="config/settings.json"):
    """Save configuration to file"""
    try:
        os.makedirs(os.path.dirname(config_file), exist_ok=True)
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=4)
        logger.info(f"Config saved to {config_file}")
    except Exception as e:
        logger.error(f"Error saving config: {e}")

def save_screenshot(frame, filename=None):
    """Save screenshot from frame"""
    try:
        import cv2
        screenshot_dir = Path("screenshots")
        screenshot_dir.mkdir(exist_ok=True)
        
        if filename is None:
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        
        filepath = screenshot_dir / filename
        cv2.imwrite(str(filepath), frame)
        logger.info(f"Screenshot saved: {filepath}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Error saving screenshot: {e}")
        return None

def get_system_info():
    """Get system information"""
    try:
        import psutil
        return {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_percent": psutil.virtual_memory().percent,
            "battery": psutil.sensors_battery().percent if hasattr(psutil, 'sensors_battery') else 0
        }
    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        return {"cpu_percent": 0, "memory_percent": 0, "battery": 0}

class FPSCounter:
    """FPS counter utility"""
    def __init__(self):
        self.fps = 0
        self.count = 0
        self.start_time = datetime.now()
    
    def update(self):
        """Update FPS counter"""
        self.count += 1
        elapsed = (datetime.now() - self.start_time).total_seconds()
        
        if elapsed >= 1.0:
            self.fps = self.count / elapsed
            self.count = 0
            self.start_time = datetime.now()
        
        return self.fps
    
    def get_fps(self):
        """Get current FPS"""
        return self.fps

# Initialize directories on import
create_directories()
