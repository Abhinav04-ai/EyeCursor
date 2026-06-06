"""
Eye Tracking Module for EmotionEye OS
Uses MediaPipe for real-time eye detection and cursor control
"""

import cv2
import numpy as np
import mediapipe as mp
from collections import deque
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class EyeTracker:
    """Advanced eye tracking system"""
    
    def __init__(self, smoothing_factor=0.7, screen_width=1920, screen_height=1080):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.smoothing_factor = smoothing_factor
        
        # Landmark indices
        self.LEFT_EYE = [362, 385, 387, 263, 373, 380]
        self.RIGHT_EYE = [33, 160, 158, 133, 153, 144]
        self.LEFT_IRIS = [468]
        self.RIGHT_IRIS = [473]
        
        # Smoothing buffer
        self.position_buffer = deque(maxlen=5)
        
        # Blink detection
        self.blink_threshold = 0.15
        self.blink_count = 0
        self.last_blink_time = datetime.now()
        self.blink_sequence = []
        
        # Head pose
        self.head_pose = {"pitch": 0, "yaw": 0, "roll": 0}
        
        # Drag mode
        self.drag_mode = False
        self.drag_threshold = 0.05
        
        logger.info("EyeTracker initialized")
    
    def get_eye_region(self, landmarks, eye_indices, frame_shape):
        """Extract eye region coordinates"""
        h, w = frame_shape[:2]
        points = []
        
        for idx in eye_indices:
            point = landmarks[idx]
            x = int(point.x * w)
            y = int(point.y * h)
            points.append((x, y))
        
        return points
    
    def calculate_eye_aspect_ratio(self, eye_points):
        """Calculate eye aspect ratio for blink detection"""
        if len(eye_points) < 6:
            return 1.0
        
        points = np.array(eye_points)
        # Vertical distances
        vertical_1 = np.linalg.norm(points[1] - points[5])
        vertical_2 = np.linalg.norm(points[2] - points[4])
        # Horizontal distance
        horizontal = np.linalg.norm(points[0] - points[3])
        
        eye_ar = (vertical_1 + vertical_2) / (2.0 * horizontal)
        return eye_ar
    
    def detect_blink(self, eye_ar_left, eye_ar_right):
        """Detect blink and track sequence"""
        current_time = datetime.now()
        
        # Average aspect ratio
        avg_ar = (eye_ar_left + eye_ar_right) / 2.0
        
        # Blink detected
        if avg_ar < self.blink_threshold:
            if (current_time - self.last_blink_time).total_seconds() > 0.3:
                self.blink_sequence.append(current_time)
                self.last_blink_time = current_time
                self.blink_count += 1
                
                # Clean old blinks (older than 1 second)
                self.blink_sequence = [
                    t for t in self.blink_sequence 
                    if (current_time - t).total_seconds() < 1.0
                ]
                
                return True
        
        return False
    
    def get_blink_type(self):
        """Determine blink type (single, double, long)"""
        if len(self.blink_sequence) >= 2:
            time_diff = (self.blink_sequence[-1] - self.blink_sequence[-2]).total_seconds()
            if time_diff < 0.3:  # Double blink
                self.blink_sequence = []
                return "double_blink"
        
        current_time = datetime.now()
        if self.blink_sequence and (current_time - self.blink_sequence[-1]).total_seconds() > 0.5:
            self.blink_sequence = []
            return "single_blink"
        
        return None
    
    def estimate_head_pose(self, landmarks):
        """Estimate head pose (pitch, yaw, roll)"""
        try:
            # Key points for head pose
            nose = landmarks[1]
            left_eye = landmarks[33]
            right_eye = landmarks[263]
            left_mouth = landmarks[61]
            right_mouth = landmarks[291]
            
            # Simple head pose estimation
            yaw = (left_eye.x - right_eye.x) * 50  # Horizontal
            pitch = (nose.y - (left_mouth.y + right_mouth.y) / 2) * 50  # Vertical
            
            self.head_pose["yaw"] = yaw
            self.head_pose["pitch"] = pitch
            
            return self.head_pose
        except:
            return self.head_pose
    
    def get_iris_position(self, landmarks, iris_idx, frame_shape):
        """Get iris position normalized"""
        h, w = frame_shape[:2]
        iris = landmarks[iris_idx]
        x = iris.x
        y = iris.y
        return x, y
    
    def iris_to_screen_coords(self, iris_x, iris_y, frame_width, frame_height):
        """Convert iris position to screen coordinates"""
        # Map iris coordinates to screen
        screen_x = iris_x * self.screen_width
        screen_y = iris_y * self.screen_height
        
        return int(screen_x), int(screen_y)
    
    def smooth_cursor(self, x, y):
        """Apply exponential smoothing to cursor position"""
        self.position_buffer.append((x, y))
        
        if len(self.position_buffer) == 0:
            return x, y
        
        # Weighted average
        smoothed_x = sum(pos[0] for pos in self.position_buffer) / len(self.position_buffer)
        smoothed_y = sum(pos[1] for pos in self.position_buffer) / len(self.position_buffer)
        
        return int(smoothed_x), int(smoothed_y)
    
    def process_frame(self, frame):
        """Process frame and extract eye tracking data"""
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(rgb_frame)
            
            h, w = frame.shape[:2]
            cursor_pos = None
            blink_detected = False
            blink_type = None
            
            if results.multi_face_landmarks and len(results.multi_face_landmarks) > 0:
                landmarks = results.multi_face_landmarks[0].landmark
                
                # Get eye regions
                left_eye = self.get_eye_region(landmarks, self.LEFT_EYE, frame.shape)
                right_eye = self.get_eye_region(landmarks, self.RIGHT_EYE, frame.shape)
                
                # Calculate eye aspect ratios
                left_ear = self.calculate_eye_aspect_ratio(left_eye)
                right_ear = self.calculate_eye_aspect_ratio(right_eye)
                
                # Detect blink
                blink_detected = self.detect_blink(left_ear, right_ear)
                blink_type = self.get_blink_type()
                
                # Get iris position (average of both eyes)
                left_iris_x, left_iris_y = self.get_iris_position(landmarks, self.LEFT_IRIS[0], frame.shape)
                right_iris_x, right_iris_y = self.get_iris_position(landmarks, self.RIGHT_IRIS[0], frame.shape)
                
                iris_x = (left_iris_x + right_iris_x) / 2
                iris_y = (left_iris_y + right_iris_y) / 2
                
                # Convert to screen coordinates
                cursor_x, cursor_y = self.iris_to_screen_coords(iris_x, iris_y, w, h)
                
                # Apply smoothing
                cursor_pos = self.smooth_cursor(cursor_x, cursor_y)
                
                # Estimate head pose
                self.estimate_head_pose(landmarks)
                
                return {
                    "success": True,
                    "cursor_pos": cursor_pos,
                    "blink_detected": blink_detected,
                    "blink_type": blink_type,
                    "eye_ar_left": left_ear,
                    "eye_ar_right": right_ear,
                    "head_pose": self.head_pose,
                    "left_eye": left_eye,
                    "right_eye": right_eye,
                    "landmarks": landmarks
                }
            
            return {
                "success": False,
                "cursor_pos": None,
                "blink_detected": False,
                "blink_type": None
            }
        
        except Exception as e:
            logger.error(f"Error in eye tracking: {e}")
            return {"success": False}
    
    def draw_landmarks(self, frame, left_eye, right_eye, cursor_pos=None):
        """Draw eye landmarks on frame"""
        h, w = frame.shape[:2]
        
        # Draw eye contours
        if left_eye:
            pts = np.array(left_eye, dtype=np.int32)
            cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
        
        if right_eye:
            pts = np.array(right_eye, dtype=np.int32)
            cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
        
        # Draw cursor position
        if cursor_pos:
            cv2.circle(frame, cursor_pos, 5, (0, 0, 255), -1)
            cv2.circle(frame, cursor_pos, 15, (0, 0, 255), 2)
        
        return frame
    
    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
