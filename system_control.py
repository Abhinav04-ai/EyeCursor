"""
System Control Module for EmotionEye OS
Handles mouse control, application launching, and system operations
"""

import pyautogui
import subprocess
import psutil
import os
import sys
import logging
import webbrowser
import time

logger = logging.getLogger(__name__)

class SystemControl:
    """System control and automation"""
    
    def __init__(self, screen_width=1920, screen_height=1080):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Disable PyAutoGUI safety
        pyautogui.FAILSAFE = False
        
        # Mouse state
        self.mouse_position = (0, 0)
        self.is_dragging = False
        self.drag_start = (0, 0)
        
        # Application paths
        self.app_paths = self._detect_app_paths()
        
        logger.info("SystemControl initialized")
    
    def _detect_app_paths(self):
        """Detect common application paths"""
        paths = {}
        
        # Windows common paths
        common_apps = {
            'chrome': [
                'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
                'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'
            ],
            'firefox': [
                'C:\\Program Files\\Mozilla Firefox\\firefox.exe',
                'C:\\Program Files (x86)\\Mozilla Firefox\\firefox.exe'
            ],
            'vscode': [
                'C:\\Program Files\\Microsoft VS Code\\Code.exe',
                'C:\\Program Files (x86)\\Microsoft VS Code\\Code.exe'
            ],
            'notepad': [
                'C:\\Windows\\System32\\notepad.exe'
            ],
            'calculator': [
                'C:\\Windows\\System32\\calc.exe'
            ]
        }
        
        for app, possible_paths in common_apps.items():
            for path in possible_paths:
                if os.path.exists(path):
                    paths[app] = path
                    break
        
        logger.info(f"Detected apps: {list(paths.keys())}")
        return paths
    
    def move_mouse(self, x, y, duration=0):
        """Move mouse cursor"""
        try:
            # Clamp to screen bounds
            x = max(0, min(x, self.screen_width - 1))
            y = max(0, min(y, self.screen_height - 1))
            
            pyautogui.moveTo(x, y, duration=duration)
            self.mouse_position = (x, y)
            return True
        except Exception as e:
            logger.error(f"Error moving mouse: {e}")
            return False
    
    def left_click(self, x=None, y=None):
        """Left mouse click"""
        try:
            if x is not None and y is not None:
                self.move_mouse(x, y)
            
            pyautogui.click()
            logger.info(f"Left click at {self.mouse_position}")
            return True
        except Exception as e:
            logger.error(f"Error left clicking: {e}")
            return False
    
    def right_click(self, x=None, y=None):
        """Right mouse click"""
        try:
            if x is not None and y is not None:
                self.move_mouse(x, y)
            
            pyautogui.click(button='right')
            logger.info(f"Right click at {self.mouse_position}")
            return True
        except Exception as e:
            logger.error(f"Error right clicking: {e}")
            return False
    
    def double_click(self, x=None, y=None):
        """Double click"""
        try:
            if x is not None and y is not None:
                self.move_mouse(x, y)
            
            pyautogui.click(clicks=2)
            logger.info(f"Double click at {self.mouse_position}")
            return True
        except Exception as e:
            logger.error(f"Error double clicking: {e}")
            return False
    
    def scroll(self, delta=3, x=None, y=None):
        """Scroll mouse wheel"""
        try:
            if x is not None and y is not None:
                self.move_mouse(x, y)
            
            pyautogui.scroll(delta)
            logger.info(f"Scrolled {delta} at {self.mouse_position}")
            return True
        except Exception as e:
            logger.error(f"Error scrolling: {e}")
            return False
    
    def start_drag(self, x, y):
        """Start mouse drag"""
        try:
            self.move_mouse(x, y)
            pyautogui.mouseDown()
            self.is_dragging = True
            self.drag_start = (x, y)
            logger.info(f"Started drag at {self.drag_start}")
            return True
        except Exception as e:
            logger.error(f"Error starting drag: {e}")
            return False
    
    def end_drag(self, x, y):
        """End mouse drag"""
        try:
            self.move_mouse(x, y)
            pyautogui.mouseUp()
            self.is_dragging = False
            logger.info(f"Ended drag at {(x, y)}")
            return True
        except Exception as e:
            logger.error(f"Error ending drag: {e}")
            return False
    
    def keyboard_input(self, keys):
        """Send keyboard input"""
        try:
            pyautogui.typewrite(keys, interval=0.05)
            logger.info(f"Typed: {keys}")
            return True
        except Exception as e:
            logger.error(f"Error typing: {e}")
            return False
    
    def key_press(self, key):
        """Press a single key"""
        try:
            pyautogui.press(key)
            logger.info(f"Pressed key: {key}")
            return True
        except Exception as e:
            logger.error(f"Error pressing key: {e}")
            return False
    
    def hotkey(self, *keys):
        """Press hotkey combination"""
        try:
            pyautogui.hotkey(*keys)
            logger.info(f"Hotkey: {keys}")
            return True
        except Exception as e:
            logger.error(f"Error with hotkey: {e}")
            return False
    
    def open_application(self, app_name):
        """Open application"""
        try:
            app_name = app_name.lower()
            
            if app_name in self.app_paths:
                subprocess.Popen(self.app_paths[app_name])
                logger.info(f"Opened {app_name}")
                return True
            else:
                # Try to open using system command
                subprocess.Popen(app_name)
                logger.info(f"Opened {app_name} via command")
                return True
        except Exception as e:
            logger.error(f"Error opening {app_name}: {e}")
            return False
    
    def open_url(self, url):
        """Open URL in browser"""
        try:
            if not url.startswith('http'):
                url = 'https://' + url
            
            webbrowser.open(url)
            logger.info(f"Opened URL: {url}")
            return True
        except Exception as e:
            logger.error(f"Error opening URL: {e}")
            return False
    
    def search_google(self, query):
        """Search on Google"""
        try:
            search_url = f"https://www.google.com/search?q={query}"
            webbrowser.open(search_url)
            logger.info(f"Searched Google for: {query}")
            return True
        except Exception as e:
            logger.error(f"Error searching Google: {e}")
            return False
    
    def search_youtube(self, query):
        """Search on YouTube"""
        try:
            search_url = f"https://www.youtube.com/results?search_query={query}"
            webbrowser.open(search_url)
            logger.info(f"Searched YouTube for: {query}")
            return True
        except Exception as e:
            logger.error(f"Error searching YouTube: {e}")
            return False
    
    def volume_up(self):
        """Increase volume"""
        try:
            pyautogui.press('volumeup')
            logger.info("Volume increased")
            return True
        except:
            return False
    
    def volume_down(self):
        """Decrease volume"""
        try:
            pyautogui.press('volumedown')
            logger.info("Volume decreased")
            return True
        except:
            return False
    
    def brightness_up(self):
        """Increase brightness"""
        try:
            pyautogui.hotkey('win', 'a')
            time.sleep(0.5)
            pyautogui.press('right')
            logger.info("Brightness increased")
            return True
        except:
            return False
    
    def brightness_down(self):
        """Decrease brightness"""
        try:
            pyautogui.hotkey('win', 'a')
            time.sleep(0.5)
            pyautogui.press('left')
            logger.info("Brightness decreased")
            return True
        except:
            return False
    
    def lock_screen(self):
        """Lock screen"""
        try:
            pyautogui.hotkey('win', 'l')
            logger.info("Screen locked")
            return True
        except Exception as e:
            logger.error(f"Error locking screen: {e}")
            return False
    
    def shutdown(self):
        """Shutdown system"""
        try:
            subprocess.run(['shutdown', '/s', '/t', '60'])
            logger.info("Shutdown initiated")
            return True
        except Exception as e:
            logger.error(f"Error shutting down: {e}")
            return False
    
    def restart(self):
        """Restart system"""
        try:
            subprocess.run(['shutdown', '/r', '/t', '60'])
            logger.info("Restart initiated")
            return True
        except Exception as e:
            logger.error(f"Error restarting: {e}")
            return False
    
    def get_battery_percentage(self):
        """Get battery percentage"""
        try:
            battery = psutil.sensors_battery()
            if battery:
                return battery.percent
            return 0
        except Exception as e:
            logger.error(f"Error getting battery: {e}")
            return 0
    
    def get_system_stats(self):
        """Get system statistics"""
        try:
            return {
                'cpu_percent': psutil.cpu_percent(interval=0.1),
                'memory_percent': psutil.virtual_memory().percent,
                'battery_percent': self.get_battery_percentage(),
                'disk_usage': psutil.disk_usage('/').percent
            }
        except Exception as e:
            logger.error(f"Error getting system stats: {e}")
            return {}
    
    def minimize_window(self):
        """Minimize current window"""
        try:
            pyautogui.hotkey('win', 'm')
            logger.info("Window minimized")
            return True
        except:
            return False
    
    def maximize_window(self):
        """Maximize current window"""
        try:
            pyautogui.hotkey('win', 'up')
            logger.info("Window maximized")
            return True
        except:
            return False
    
    def close_window(self):
        """Close current window"""
        try:
            pyautogui.hotkey('alt', 'F4')
            logger.info("Window closed")
            return True
        except:
            return False
