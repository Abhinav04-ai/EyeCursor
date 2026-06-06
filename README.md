# 🤖 EmotionEye OS - AI Eye Cursor + Emotion Based Computer Control

## Overview
**EmotionEye OS** is a cutting-edge Python application that combines advanced computer vision, AI emotion detection, and voice recognition to create an innovative hands-free computer control system. Control your computer using eye movements, emotions, and voice commands!

## 🌟 Key Features

### 1. **Eye-Controlled Cursor**
- Real-time iris tracking using MediaPipe
- Smooth, lag-free cursor movement
- Intelligent eye aspect ratio calculation
- Calibration-based accuracy

### 2. **Blink-Based Controls**
- 👁️ **Single Blink** → Left Click
- 👁️ **Double Blink** → Double Click  
- 👁️ **Long Blink** → Right Click
- 👄 **Mouth Open** → Drag Mode
- 📜 **Head Tilt** → Scroll

### 3. **7-Emotion Detection AI**
- 😊 Happy
- 😔 Sad
- 😠 Angry
- 😲 Surprised
- 😐 Neutral
- 😴 Sleepy
- 🎯 Focused

### 4. **Emotion-Based Actions**
| Emotion | Action |
|---------|--------|
| Happy | Play cheerful music |
| Sad | Show motivational content |
| Angry | Lower screen brightness |
| Surprised | Auto screenshot |
| Focused | Enable focus mode |
| Sleepy | Show wake-up alert |
| Neutral | Normal operation |

### 5. **AI Voice Assistant (Jarvis-like)**
**Supported Commands:**
- `open chrome` - Launch Chrome browser
- `open vscode` - Launch VS Code
- `open notepad` - Open Notepad
- `play music` - Start music playback
- `pause` - Pause music
- `volume up/down` - Adjust volume
- `take screenshot` - Capture screen
- `search youtube [query]` - Search on YouTube
- `search google [query]` - Search on Google
- `system status` - Get system info
- `battery percentage` - Check battery
- `shutdown` - Shutdown system
- `restart` - Restart system
- `lock screen` - Lock Windows
- `brightness up/down` - Adjust brightness

### 6. **Modern Dashboard UI**
- Real-time webcam feed with tracking visualization
- Live emotion status indicator
- Performance metrics (FPS, CPU, RAM, Battery)
- System notifications and alerts
- Futuristic dark theme with neon effects
- Responsive layout design

### 7. **Safety Features**
- Auto-pause on face not detected
- Eye strain warning system
- FPS optimization for smooth performance
- Low light detection and alerts
- Automatic recalibration
- Gesture-based shortcuts

## 🛠️ System Requirements

### Hardware
- **Webcam** - 1080p or higher recommended
- **Microphone** - For voice commands
- **Processor** - Intel i5/AMD Ryzen 5 or better
- **RAM** - 8GB minimum (16GB recommended)
- **Storage** - 2GB free space

### Software
- **Python** 3.8+
- **Windows 10/11**
- **pip** (Python package manager)

## 📦 Installation

### Step 1: Clone/Download Project
```bash
cd Desktop
git clone https://github.com/yourusername/EmotionEyeOS.git
cd "EYE Cursor"
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python main.py
```

## 📋 Configuration

### Edit `config/settings.json`
```json
{
  "eye_tracking": {
    "enabled": true,
    "smoothing": 0.7,
    "confidence_threshold": 0.5
  },
  "emotion_detection": {
    "enabled": true,
    "update_interval": 0.5
  },
  "voice_assistant": {
    "enabled": true,
    "language": "en-US"
  },
  "performance": {
    "max_fps": 30,
    "webcam_width": 640,
    "webcam_height": 480
  }
}
```

## 🎮 How to Use

### Starting the Application
1. Run `python main.py`
2. Dashboard opens with live webcam feed
3. System automatically detects your face
4. Click "START" button to activate tracking

### Eye Tracking
- Your iris position controls the mouse cursor
- Look at where you want to click
- Blink to execute the action

### Voice Commands
- Speak your command clearly
- System processes and executes
- Visual feedback shown in dashboard

### Emotion-Based Control
- System continuously analyzes your expression
- Automatically performs contextual actions
- Logs all actions for history

## 🔧 Troubleshooting

### No Face Detected
- **Solution**: Ensure good lighting (50+ lux)
- Position your face 30-60cm from camera
- Check camera is not covered

### Inaccurate Eye Tracking
- **Solution**: Run calibration (Press 'C')
- Move eyes in circular motion
- Ensure no glare on screen

### Voice Recognition Not Working
- **Solution**: Check microphone is connected
- Verify audio input in Windows settings
- Speak clearly and loudly

### High CPU Usage
- **Solution**: Reduce FPS in config (max_fps: 20)
- Close other applications
- Lower video resolution

### No Emotion Detection
- **Solution**: Ensure face is clearly visible
- Good lighting is essential
- Move closer to camera

## 📊 Performance Optimization

### For Better Performance:
1. Use wired camera (USB 3.0+)
2. Close unnecessary applications
3. Update GPU drivers
4. Use lower video resolution
5. Reduce max FPS if needed

### Recommended Settings:
```json
"performance": {
  "max_fps": 25,
  "webcam_width": 640,
  "webcam_height": 480
}
```

## 📁 Project Structure
```
EYE Cursor/
├── main.py                 # Main application
├── eye_tracking.py        # Eye tracking module
├── emotion_ai.py          # Emotion detection
├── voice_assistant.py     # Voice recognition
├── system_control.py      # System automation
├── dashboard.py           # UI Dashboard
├── utils.py               # Utilities
├── requirements.txt       # Dependencies
├── config/
│   └── settings.json      # Configuration
├── logs/                  # Log files
├── screenshots/           # Captured screenshots
└── README.md             # This file
```

## 🔐 Privacy & Security

- All processing happens locally on your machine
- No data is sent to external servers
- Voice commands are processed on-device
- Screenshots are saved locally only
- Full source code is available for review

## ⚡ Keyboard Shortcuts

| Key | Function |
|-----|----------|
| `Q` | Quit application |
| `P` | Pause/Resume tracking |
| `C` | Calibrate eye tracker |
| `S` | Toggle eye tracking |
| `E` | Toggle emotion detection |
| `V` | Toggle voice assistant |
| `ESC` | Emergency stop |

## 🎓 Advanced Features

### Calibration Mode
- Press 'C' to enter calibration
- Follow the dots on screen
- Improves accuracy significantly

### Focus Mode
- Automatically detects focused expression
- Blocks distracting notifications
- Optimizes system resources

### Screen Time Analytics
- Tracks usage patterns
- Generates reports
- Helps monitor productivity

### Gesture Shortcuts
- Swipe right: Next window
- Swipe left: Previous window
- Double tap: Double click
- Long hold: Right click

## 🚀 Advanced Use Cases

### Professional Usage
- Hands-free presentations
- Accessibility assistance
- Multitasking optimization

### Gaming
- Alternative control method
- Head-tracking aiming
- Emotion-based power-ups

### Productivity
- Focus mode activation
- Hands-free command execution
- Stress level monitoring

### Research
- Emotion detection studies
- Eye tracking research
- Human-computer interaction

## 📈 Logs & Debugging

### View Logs
```bash
# Latest log file
tail logs/emotion_eye_*.log

# Monitor in real-time
Get-Content logs/emotion_eye_*.log -Wait
```

### Log Levels
- **INFO**: General information
- **WARNING**: Important notices
- **ERROR**: Error messages with context

## 🤝 Contributing
Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📝 License
This project is licensed under the MIT License - see LICENSE file for details.

## 🙏 Acknowledgments
- MediaPipe for face and iris detection
- OpenCV for computer vision
- CustomTkinter for modern UI
- All open-source contributors

## 📧 Support & Contact

**For Issues & Questions:**
- Create an GitHub issue
- Check troubleshooting section
- Review logs in `/logs` folder

**Feature Requests:**
- Add to GitHub Issues with "enhancement" label
- Provide detailed use case
- Include priority level

## 🔄 Updates & Roadmap

### Upcoming Features
- GPU acceleration support
- Multi-face detection
- Improved emotion models
- Custom gesture mapping
- Mobile app integration
- Cloud sync capability

### Version History
- **v1.0.0** - Initial release
  - Basic eye tracking
  - 7 emotion detection
  - Voice commands
  - Dashboard UI

## ⚠️ Important Notes

1. **Webcam**: Ensure your webcam is functioning properly
2. **Privacy**: The system processes video locally - no cloud transmission
3. **Permissions**: Grant microphone access for voice assistant
4. **Performance**: Close heavy applications for best performance
5. **Eye Health**: Take regular breaks to prevent eye strain

## 🎯 Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Webcam tested and working
- [ ] Microphone connected and tested
- [ ] Run `python main.py`
- [ ] Allow camera/microphone permissions
- [ ] Position face in frame
- [ ] Click START button

## 📚 Additional Resources

- [MediaPipe Documentation](https://mediapipe.dev/)
- [OpenCV Documentation](https://docs.opencv.org/)
- [CustomTkinter Wiki](https://github.com/TomSchimansky/CustomTkinter/wiki)
- [PyAutoGUI Guide](https://pyautogui.readthedocs.io/)

---

**Created with ❤️ for the AI & Computer Vision Community**

**Made by: Abhinav Jha | EmotionEye OS**

Last Updated: 2024
