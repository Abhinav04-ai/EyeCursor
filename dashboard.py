"""
Dashboard UI Module for EmotionEye OS
Modern futuristic dashboard using CustomTkinter
"""

import customtkinter as ctk
from PIL import Image, ImageTk, ImageDraw
import cv2
import threading
import logging
from datetime import datetime
from utils import get_system_info, FPSCounter

logger = logging.getLogger(__name__)

class EmotionEyeDashboard:
    """Futuristic AI dashboard"""
    
    def __init__(self, width=1600, height=900):
        self.root = ctk.CTk()
        self.root.title("EmotionEye OS - AI Eye Cursor + Emotion Control")
        self.root.geometry(f"{width}x{height}")
        self.root.configure(fg_color="#0a0e27")
        
        # Colors
        self.bg_color = "#0a0e27"
        self.primary_color = "#00ff41"
        self.secondary_color = "#00ccff"
        self.accent_color = "#ff00ff"
        self.text_color = "#ffffff"
        
        self.width = width
        self.height = height
        
        # State
        self.active_mode = "Idle"
        self.current_emotion = "neutral"
        self.current_fps = 0
        self.is_running = False
        
        # FPS Counter
        self.fps_counter = FPSCounter()
        
        self.setup_ui()
        logger.info("Dashboard initialized")
    
    def setup_ui(self):
        """Setup dashboard UI"""
        # Main container
        main_frame = ctk.CTkFrame(self.root, fg_color=self.bg_color)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        header_frame = self.create_header(main_frame)
        header_frame.pack(fill="x", pady=(0, 10))
        
        # Main content area
        content_frame = ctk.CTkFrame(main_frame, fg_color=self.bg_color)
        content_frame.pack(fill="both", expand=True)
        
        # Left panel - Camera feed
        left_panel = ctk.CTkFrame(content_frame, fg_color="#1a1f3a", corner_radius=10)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        self.camera_label = ctk.CTkLabel(
            left_panel,
            text="📷 CAMERA FEED",
            text_color=self.primary_color,
            font=("Helvetica", 14, "bold")
        )
        self.camera_label.pack(pady=10)
        
        # Camera feed placeholder
        self.feed_frame = ctk.CTkFrame(
            left_panel,
            fg_color="#0f1429",
            width=600,
            height=480,
            corner_radius=5
        )
        self.feed_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Right panel - Info
        right_panel = ctk.CTkFrame(content_frame, fg_color=self.bg_color)
        right_panel.pack(side="right", fill="both", padx=(5, 0))
        
        # Emotion panel
        emotion_panel = ctk.CTkFrame(right_panel, fg_color="#1a1f3a", corner_radius=10)
        emotion_panel.pack(fill="x", padx=5, pady=5)
        
        ctk.CTkLabel(
            emotion_panel,
            text="😊 EMOTION STATUS",
            text_color=self.primary_color,
            font=("Helvetica", 12, "bold")
        ).pack(pady=10, padx=10)
        
        self.emotion_label = ctk.CTkLabel(
            emotion_panel,
            text="NEUTRAL",
            text_color=self.secondary_color,
            font=("Helvetica", 28, "bold")
        )
        self.emotion_label.pack(pady=5)
        
        self.emotion_confidence_label = ctk.CTkLabel(
            emotion_panel,
            text="Confidence: 0%",
            text_color=self.text_color,
            font=("Helvetica", 10)
        )
        self.emotion_confidence_label.pack(pady=5, padx=10)
        
        # Performance panel
        perf_panel = ctk.CTkFrame(right_panel, fg_color="#1a1f3a", corner_radius=10)
        perf_panel.pack(fill="x", padx=5, pady=5)
        
        ctk.CTkLabel(
            perf_panel,
            text="⚡ PERFORMANCE",
            text_color=self.primary_color,
            font=("Helvetica", 12, "bold")
        ).pack(pady=10, padx=10)
        
        self.fps_label = ctk.CTkLabel(
            perf_panel,
            text="FPS: 0",
            text_color=self.secondary_color,
            font=("Helvetica", 10)
        )
        self.fps_label.pack(pady=2, padx=10, anchor="w")
        
        self.cpu_label = ctk.CTkLabel(
            perf_panel,
            text="CPU: 0%",
            text_color=self.secondary_color,
            font=("Helvetica", 10)
        )
        self.cpu_label.pack(pady=2, padx=10, anchor="w")
        
        self.memory_label = ctk.CTkLabel(
            perf_panel,
            text="RAM: 0%",
            text_color=self.secondary_color,
            font=("Helvetica", 10)
        )
        self.memory_label.pack(pady=2, padx=10, anchor="w")
        
        self.battery_label = ctk.CTkLabel(
            perf_panel,
            text="Battery: 0%",
            text_color=self.secondary_color,
            font=("Helvetica", 10)
        )
        self.battery_label.pack(pady=2, padx=10, anchor="w")
        
        # Mode panel
        mode_panel = ctk.CTkFrame(right_panel, fg_color="#1a1f3a", corner_radius=10)
        mode_panel.pack(fill="x", padx=5, pady=5)
        
        ctk.CTkLabel(
            mode_panel,
            text="🎯 ACTIVE MODE",
            text_color=self.primary_color,
            font=("Helvetica", 12, "bold")
        ).pack(pady=10, padx=10)
        
        self.mode_label = ctk.CTkLabel(
            mode_panel,
            text="IDLE",
            text_color=self.accent_color,
            font=("Helvetica", 14, "bold")
        )
        self.mode_label.pack(pady=10)
        
        # Controls panel
        controls_panel = ctk.CTkFrame(right_panel, fg_color="#1a1f3a", corner_radius=10)
        controls_panel.pack(fill="x", padx=5, pady=5)
        
        ctk.CTkLabel(
            controls_panel,
            text="🎮 CONTROLS",
            text_color=self.primary_color,
            font=("Helvetica", 12, "bold")
        ).pack(pady=10, padx=10)
        
        button_frame = ctk.CTkFrame(controls_panel, fg_color="#1a1f3a")
        button_frame.pack(fill="x", padx=10, pady=10)
        
        start_btn = ctk.CTkButton(
            button_frame,
            text="▶ START",
            command=self.on_start,
            fg_color=self.primary_color,
            text_color="#000000",
            font=("Helvetica", 10, "bold"),
            corner_radius=5
        )
        start_btn.pack(side="left", padx=2, fill="x", expand=True)
        
        stop_btn = ctk.CTkButton(
            button_frame,
            text="⏹ STOP",
            command=self.on_stop,
            fg_color=self.accent_color,
            text_color="#000000",
            font=("Helvetica", 10, "bold"),
            corner_radius=5
        )
        stop_btn.pack(side="left", padx=2, fill="x", expand=True)
        
        # Footer
        footer_frame = ctk.CTkFrame(main_frame, fg_color="#1a1f3a", corner_radius=10)
        footer_frame.pack(fill="x", pady=(10, 0))
        
        self.info_label = ctk.CTkLabel(
            footer_frame,
            text="🟢 System Ready | Eye Tracking: OFF | Emotion Detection: OFF | Voice Assistant: OFF",
            text_color=self.primary_color,
            font=("Helvetica", 10),
            wraplength=500
        )
        self.info_label.pack(pady=10, padx=10)
    
    def create_header(self, parent):
        """Create header section"""
        header = ctk.CTkFrame(parent, fg_color="#1a1f3a", corner_radius=10)
        
        title_label = ctk.CTkLabel(
            header,
            text="🤖 EmotionEye OS - AI Eye Cursor + Emotion Based Control",
            text_color=self.primary_color,
            font=("Helvetica", 18, "bold")
        )
        title_label.pack(pady=15)
        
        subtitle_label = ctk.CTkLabel(
            header,
            text="Advanced Computer Control System with Emotion Detection & Eye Tracking",
            text_color=self.secondary_color,
            font=("Helvetica", 11)
        )
        subtitle_label.pack(pady=(0, 10))
        
        return header
    
    def update_camera_feed(self, frame):
        """Update camera feed in dashboard"""
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Resize to fit
            h, w = rgb_frame.shape[:2]
            aspect_ratio = w / h
            new_width = 600
            new_height = int(new_width / aspect_ratio)
            
            rgb_frame = cv2.resize(rgb_frame, (new_width, new_height))
            
            # Convert to PIL
            pil_image = Image.fromarray(rgb_frame)
            photo = ImageTk.PhotoImage(pil_image)
            
            self.feed_frame.photo = photo
            
            if hasattr(self.feed_frame, 'image_label'):
                self.feed_frame.image_label.configure(image=photo)
            else:
                self.feed_frame.image_label = ctk.CTkLabel(
                    self.feed_frame,
                    image=photo,
                    text=""
                )
                self.feed_frame.image_label.pack(fill="both", expand=True)
        
        except Exception as e:
            logger.error(f"Error updating camera feed: {e}")
    
    def update_emotion_status(self, emotion, confidence):
        """Update emotion status"""
        self.current_emotion = emotion
        self.emotion_label.configure(text=emotion.upper())
        self.emotion_confidence_label.configure(
            text=f"Confidence: {confidence*100:.1f}%"
        )
    
    def update_performance(self, fps, cpu, memory, battery):
        """Update performance stats"""
        self.current_fps = fps
        self.fps_label.configure(text=f"FPS: {fps:.1f}")
        self.cpu_label.configure(text=f"CPU: {cpu:.1f}%")
        self.memory_label.configure(text=f"RAM: {memory:.1f}%")
        self.battery_label.configure(text=f"Battery: {battery:.0f}%")
    
    def update_mode(self, mode):
        """Update active mode"""
        self.active_mode = mode
        color = self.accent_color if mode != "Idle" else self.primary_color
        self.mode_label.configure(text=mode, text_color=color)
    
    def update_info(self, message):
        """Update info message"""
        self.info_label.configure(text=message)
    
    def on_start(self):
        """Start button callback"""
        self.update_info("🟢 Starting EmotionEye OS...")
        self.root.after(100, lambda: self.update_info("🟢 System Started | Initializing modules..."))
    
    def on_stop(self):
        """Stop button callback"""
        self.update_info("🔴 Stopping EmotionEye OS...")
    
    def run(self):
        """Run dashboard"""
        self.is_running = True
        self.root.mainloop()
    
    def close(self):
        """Close dashboard"""
        self.is_running = False
        try:
            self.root.quit()
        except:
            pass
