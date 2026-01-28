# Face Detection & Age Estimation Web App

Modern web application for face detection and age estimation with real-time camera feed and image upload capabilities.

## Features

- 🎥 **Live Camera Detection** - Real-time face detection with webcam
- 📸 **Image Upload** - Drag & drop or click to upload images
- 🧠 **AI Age Estimation** - Advanced age prediction algorithms
- 📱 **Responsive Design** - Works on desktop and mobile
- ✨ **Modern UI** - Beautiful, interactive interface

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Web Application (Recommended)
```bash
python app.py
```
Then open: http://localhost:5000

### Command Line
```bash
# Camera detection
python main.py

# Image detection
python main.py --mode image --image imageapp.jpg
```

## Web Interface

1. **Live Camera Mode**
   - Click "Live Camera" tab
   - Click "Start Camera" button
   - Allow camera permissions
   - See real-time face detection with age estimation

2. **Image Upload Mode**
   - Click "Upload Image" tab
   - Drag & drop image or click to select
   - View processed results with detected faces and ages

## Files

- `app.py` - Flask web application
- `main.py` - Command line application
- `templates/index.html` - Web interface
- `static/style.css` - Styling
- `static/script.js` - Interactive functionality
- `requirements.txt` - Dependencies
- `imageapp.jpg` - Sample image