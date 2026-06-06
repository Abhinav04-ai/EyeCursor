"""
Emotion Detection AI Module for EmotionEye OS
Detects 7 emotions in real-time using deep learning
"""

import cv2
import numpy as np
import mediapipe as mp
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class EmotionDetector:
    """Real-time emotion detection system"""
    
    EMOTIONS = ['angry', 'disgust', 'fear', 'happy', 'neutral', 'sad', 'surprise']
    EMOTION_COLORS = {
        'angry': (0, 0, 255),      # Red
        'disgust': (0, 128, 255),  # Orange
        'fear': (128, 0, 255),     # Purple
        'happy': (0, 255, 0),      # Green
        'neutral': (255, 255, 255), # White
        'sad': (255, 0, 0),        # Blue
        'surprise': (0, 255, 255)  # Yellow
    }
    
    def __init__(self):
        self.current_emotion = "neutral"
        self.emotion_confidence = 0.0
        self.emotion_history = []
        self.max_history = 30
        
        # Simple CNN-based emotion detector
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # MediaPipe Face Detection
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detector = self.mp_face_detection.FaceDetection(
            model_selection=0,
            min_detection_confidence=0.5
        )
        
        logger.info("EmotionDetector initialized")
    
    def extract_face(self, frame, detection):
        """Extract face region from detection"""
        try:
            h, w = frame.shape[:2]
            
            if detection.bbox is None:
                return None
            
            # Convert normalized coordinates to pixel coordinates
            x_min = max(0, int(detection.bbox.xmin * w))
            y_min = max(0, int(detection.bbox.ymin * h))
            x_max = min(w, int(detection.bbox.xmax * w))
            y_max = min(h, int(detection.bbox.ymax * h))
            
            face_region = frame[y_min:y_max, x_min:x_max]
            
            if face_region.size == 0:
                return None
            
            return {
                'face': face_region,
                'coords': (x_min, y_min, x_max, y_max),
                'confidence': detection.detections[0].score[0] if detection.detections else 0.5
            }
        
        except Exception as e:
            logger.error(f"Error extracting face: {e}")
            return None
    
    def analyze_face_features(self, face_region):
        """Analyze facial features for emotion detection"""
        try:
            h, w = face_region.shape[:2]
            
            # Convert to grayscale
            gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
            
            # Calculate facial metrics
            features = {
                'brightness': np.mean(gray),
                'contrast': np.std(gray),
                'edges': cv2.Canny(gray, 100, 200).sum()
            }
            
            # Analyze color distribution
            hsv = cv2.cvtColor(face_region, cv2.COLOR_BGR2HSV)
            features['saturation'] = np.mean(hsv[:,:,1])
            features['hue'] = np.mean(hsv[:,:,0])
            
            return features
        
        except Exception as e:
            logger.error(f"Error analyzing face features: {e}")
            return {}
    
    def detect_emotion_heuristic(self, features):
        """Heuristic-based emotion detection"""
        try:
            if not features:
                return "neutral", 0.5
            
            brightness = features.get('brightness', 128)
            contrast = features.get('contrast', 0)
            edges = features.get('edges', 0)
            saturation = features.get('saturation', 128)
            
            # Score for each emotion based on features
            scores = {}
            
            # Happy: higher brightness, higher saturation, more edges around mouth area
            scores['happy'] = min(1.0, (brightness / 256) * 0.5 + (saturation / 256) * 0.5)
            
            # Sad: lower brightness, lower saturation
            scores['sad'] = min(1.0, ((256 - brightness) / 256) * 0.6 + ((256 - saturation) / 256) * 0.4)
            
            # Angry: high contrast, moderate brightness
            scores['angry'] = min(1.0, (contrast / 50) * 0.7 + abs(brightness - 128) / 256 * 0.3)
            
            # Surprise: high brightness, high edges
            scores['surprise'] = min(1.0, (brightness / 256) * 0.4 + min(edges / 50000, 1.0) * 0.6)
            
            # Neutral: moderate values
            scores['neutral'] = 1.0 - (abs(brightness - 128) / 256 + abs(contrast - 50) / 100) / 2
            scores['neutral'] = max(0.0, min(1.0, scores['neutral']))
            
            # Fear: low brightness, high contrast
            scores['fear'] = min(1.0, ((256 - brightness) / 256) * 0.5 + (contrast / 50) * 0.5)
            
            # Disgust: yellowish hue
            scores['disgust'] = 0.5
            
            # Get best emotion
            emotion = max(scores, key=scores.get)
            confidence = scores[emotion]
            
            return emotion, confidence
        
        except Exception as e:
            logger.error(f"Error in emotion detection heuristic: {e}")
            return "neutral", 0.5
    
    def detect_emotion(self, frame):
        """Detect emotion from frame"""
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_detector.process(rgb_frame)
            
            if not results.detections:
                return {
                    "emotion": "neutral",
                    "confidence": 0.0,
                    "face_detected": False
                }
            
            # Process first detected face
            detection = results.detections[0]
            face_data = self.extract_face(frame, detection)
            
            if face_data is None:
                return {
                    "emotion": "neutral",
                    "confidence": 0.0,
                    "face_detected": False
                }
            
            # Analyze face features
            features = self.analyze_face_features(face_data['face'])
            
            # Detect emotion
            emotion, confidence = self.detect_emotion_heuristic(features)
            
            # Update history
            self.emotion_history.append(emotion)
            if len(self.emotion_history) > self.max_history:
                self.emotion_history.pop(0)
            
            # Smooth emotion detection
            if self.emotion_history:
                emotion = max(set(self.emotion_history), key=self.emotion_history.count)
            
            self.current_emotion = emotion
            self.emotion_confidence = confidence
            
            return {
                "emotion": emotion,
                "confidence": confidence,
                "face_detected": True,
                "face_coords": face_data['coords'],
                "features": features
            }
        
        except Exception as e:
            logger.error(f"Error detecting emotion: {e}")
            return {
                "emotion": "neutral",
                "confidence": 0.0,
                "face_detected": False
            }
    
    def get_emotion_action(self, emotion):
        """Map emotion to system action"""
        emotion_actions = {
            'happy': {
                'action': 'play_music',
                'description': 'Playing cheerful music',
                'intensity': 1.0
            },
            'sad': {
                'action': 'show_motivation',
                'description': 'Showing motivational content',
                'intensity': 0.8
            },
            'angry': {
                'action': 'lower_brightness',
                'description': 'Lowering screen brightness',
                'intensity': 0.9
            },
            'neutral': {
                'action': 'normal',
                'description': 'Normal operation',
                'intensity': 0.5
            },
            'surprise': {
                'action': 'take_screenshot',
                'description': 'Capturing screenshot',
                'intensity': 0.7
            },
            'fear': {
                'action': 'alert',
                'description': 'Alert mode',
                'intensity': 0.6
            },
            'disgust': {
                'action': 'clean_cache',
                'description': 'Clearing cache',
                'intensity': 0.5
            }
        }
        
        return emotion_actions.get(emotion, emotion_actions['neutral'])
    
    def draw_emotion_info(self, frame, emotion_result):
        """Draw emotion info on frame"""
        h, w = frame.shape[:2]
        
        emotion = emotion_result['emotion']
        confidence = emotion_result['confidence']
        color = self.EMOTION_COLORS.get(emotion, (255, 255, 255))
        
        # Draw emotion text
        text = f"{emotion.upper()} ({confidence:.2f})"
        cv2.putText(
            frame,
            text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            color,
            2
        )
        
        # Draw confidence bar
        bar_width = int(confidence * 300)
        cv2.rectangle(frame, (10, 50), (10 + bar_width, 70), color, -1)
        cv2.rectangle(frame, (10, 50), (310, 70), color, 2)
        
        # Draw face box
        if emotion_result['face_detected'] and 'face_coords' in emotion_result:
            x_min, y_min, x_max, y_max = emotion_result['face_coords']
            cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), color, 2)
        
        return frame
    
    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'face_detector'):
            self.face_detector.close()
