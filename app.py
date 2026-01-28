from flask import Flask, render_template, Response, jsonify, request
import cv2
import numpy as np
import base64
import io
from PIL import Image
import threading
import time

app = Flask(__name__)

class FaceDetector:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
    def estimate_age(self, face_region):
        gray_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        h, w = gray_face.shape
        
        # Resize to standard size for consistent analysis
        normalized_face = cv2.resize(gray_face, (100, 100))
        
        # Feature 1: Skin smoothness (younger faces are smoother)
        blur = cv2.GaussianBlur(normalized_face, (3, 3), 0)
        smoothness = np.std(normalized_face.astype(float) - blur.astype(float))
        
        # Feature 2: Eye area analysis (children have larger eye-to-face ratio)
        eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        eyes = eye_cascade.detectMultiScale(normalized_face, 1.1, 3)
        eye_ratio = len(eyes) / 2.0 if len(eyes) > 0 else 0
        
        # Feature 3: Face brightness (younger faces tend to be brighter)
        brightness = np.mean(normalized_face)
        
        # Feature 4: Texture variance (older faces have more texture)
        texture_var = np.var(normalized_face)
        
        # Feature 5: Edge density (wrinkles create more edges)
        edges = cv2.Canny(normalized_face, 30, 100)
        edge_density = np.sum(edges > 0) / (100 * 100)
        
        # Improved scoring system (lower score = younger)
        age_score = 0
        
        # Smoothness scoring (adjusted thresholds)
        if smoothness < 8:  # Very smooth
            age_score += 0
        elif smoothness < 12:
            age_score += 1
        elif smoothness < 18:
            age_score += 2
        else:
            age_score += 3
        
        # Brightness scoring (brighter = younger)
        if brightness > 130:
            age_score += 0
        elif brightness > 110:
            age_score += 1
        elif brightness > 90:
            age_score += 2
        else:
            age_score += 3
        
        # Texture variance (less texture = younger)
        if texture_var < 400:
            age_score += 0
        elif texture_var < 800:
            age_score += 1
        elif texture_var < 1200:
            age_score += 2
        else:
            age_score += 3
        
        # Edge density (fewer edges = younger)
        if edge_density < 0.05:
            age_score += 0
        elif edge_density < 0.1:
            age_score += 1
        elif edge_density < 0.15:
            age_score += 2
        else:
            age_score += 3
        
        # Eye detection bonus (good eye detection often means younger)
        if eye_ratio >= 1.0:  # Both eyes detected
            age_score -= 1
        
        # Ensure score is not negative
        age_score = max(0, age_score)
        
        # More accurate age classification
        if age_score <= 2:
            return "Young (16-25)"
        elif age_score <= 5:
            return "Adult (26-35)"
        elif age_score <= 8:
            return "Mature (36-50)"
        else:
            return "Senior (50+)"
    
    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))
        
        results = []
        for (x, y, w, h) in faces:
            face_region = frame[y:y+h, x:x+w]
            if face_region.size > 0:
                age = self.estimate_age(face_region)
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Age: {age}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                results.append({
                    'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h),
                    'age': age
                })
        
        return frame, results

detector = FaceDetector()

def get_working_camera():
    """Find a working camera"""
    for i in range(5):  # Try camera indices 0-4
        try:
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)  # Use DirectShow on Windows
            if cap.isOpened():
                # Test if we can actually read frames
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_FPS, 30)
                
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"Working camera found at index {i}")
                    return cap
                else:
                    cap.release()
            else:
                cap.release()
        except Exception as e:
            print(f"Camera {i} error: {e}")
            continue
    
    print("No working camera found")
    return None

def generate_frames():
    camera = get_working_camera()
    if camera is None:
        # Generate a placeholder frame
        placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(placeholder, "No Camera Available", (150, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        ret, buffer = cv2.imencode('.jpg', placeholder)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        return
    
    try:
        while True:
            success, frame = camera.read()
            if not success:
                break
            
            frame = cv2.flip(frame, 1)
            processed_frame, _ = detector.process_frame(frame)
            
            ret, buffer = cv2.imencode('.jpg', processed_frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    except Exception as e:
        print(f"Streaming error: {e}")
    finally:
        if camera:
            camera.release()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/test_camera')
def test_camera():
    camera = get_working_camera()
    if camera is not None:
        camera.release()
        return jsonify({'status': 'success', 'message': 'Camera is working'})
    else:
        return jsonify({'status': 'error', 'message': 'No camera found or camera is being used by another application'})

@app.route('/upload_image', methods=['POST'])
def upload_image():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'})
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No image selected'})
        
        image = Image.open(file.stream)
        image_array = np.array(image)
        
        if len(image_array.shape) == 3:
            image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        
        processed_frame, results = detector.process_frame(image_array)
        processed_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
        
        pil_image = Image.fromarray(processed_frame)
        buffer = io.BytesIO()
        pil_image.save(buffer, format='JPEG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return jsonify({
            'success': True,
            'image': f'data:image/jpeg;base64,{img_str}',
            'faces': results
        })
    
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    print("Starting Face Detection Web App...")
    print("Testing camera availability...")
    
    # Test camera on startup
    test_cam = get_working_camera()
    if test_cam:
        print("Camera test successful!")
        test_cam.release()
    else:
        print("Warning: No camera detected. Image upload will still work.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)