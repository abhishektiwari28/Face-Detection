import cv2
import numpy as np
import argparse
import os

class FaceDetector:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        
    def estimate_age(self, face_region, face_width, face_height):
        """Improved age estimation using multiple features"""
        gray_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        # Feature 1: Face size (children have smaller faces)
        face_area = face_width * face_height
        
        # Feature 2: Texture analysis (wrinkles, smoothness)
        texture_variance = np.var(gray_face)
        
        # Feature 3: Edge density (more edges = older)
        edges = cv2.Canny(gray_face, 50, 150)
        edge_density = np.sum(edges > 0) / (face_width * face_height)
        
        # Feature 4: Eye detection (children have different eye proportions)
        eyes = self.eye_cascade.detectMultiScale(gray_face, 1.1, 3)
        eye_count = len(eyes)
        
        # Scoring system
        age_score = 0
        
        # Size scoring
        if face_area < 3000:
            age_score += 0  # Child
        elif face_area < 8000:
            age_score += 1  # Young
        elif face_area < 15000:
            age_score += 2  # Adult
        else:
            age_score += 3  # Senior
        
        # Texture scoring
        if texture_variance < 300:
            age_score += 0
        elif texture_variance < 600:
            age_score += 1
        elif texture_variance < 900:
            age_score += 2
        else:
            age_score += 3
        
        # Edge density scoring
        if edge_density < 0.1:
            age_score += 0
        elif edge_density < 0.2:
            age_score += 1
        elif edge_density < 0.3:
            age_score += 2
        else:
            age_score += 3
        
        # Final age classification
        if age_score <= 2:
            return "Child (5-15)"
        elif age_score <= 4:
            return "Young (16-30)"
        elif age_score <= 6:
            return "Adult (31-50)"
        else:
            return "Senior (50+)"
    
    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Improved face detection parameters
        faces = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.05,  # More sensitive
            minNeighbors=6,    # More strict
            minSize=(50, 50),  # Larger minimum size
            maxSize=(300, 300) # Maximum size limit
        )
        
        for (x, y, w, h) in faces:
            # Extract face region with padding
            padding = 10
            y1 = max(0, y - padding)
            y2 = min(frame.shape[0], y + h + padding)
            x1 = max(0, x - padding)
            x2 = min(frame.shape[1], x + w + padding)
            
            face_region = frame[y1:y2, x1:x2]
            
            if face_region.size > 0:
                age = self.estimate_age(face_region, w, h)
                
                # Draw face rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Draw age label with background
                label = f"Age: {age}"
                (label_width, label_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(frame, (x, y-label_height-10), (x+label_width, y), (0, 255, 0), -1)
                cv2.putText(frame, label, (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
                
                # Show confidence indicator
                cv2.putText(frame, "Face Detected", (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        return frame
    
    def run_camera(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Camera not found")
            return
        
        # Set camera properties for better detection
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("Face Detection Started!")
        print("Press 'q' to quit")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to read from camera")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            processed_frame = self.process_frame(frame)
            
            # Add instructions
            cv2.putText(processed_frame, "Press 'q' to quit", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Face Detection with Age Estimation', processed_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print("Camera closed")
    
    def process_image(self, image_path):
        if not os.path.exists(image_path):
            print(f"Error: Image {image_path} not found")
            return
        
        image = cv2.imread(image_path)
        if image is None:
            print(f"Error: Could not load {image_path}")
            return
        
        print(f"Processing image: {image_path}")
        
        # Resize image if too large
        height, width = image.shape[:2]
        if width > 800:
            scale = 800 / width
            new_width = int(width * scale)
            new_height = int(height * scale)
            image = cv2.resize(image, (new_width, new_height))
        
        processed_image = self.process_frame(image)
        
        cv2.imshow('Face Detection - Press any key to close', processed_image)
        print("Press any key in the image window to close")
        cv2.waitKey(0)
        cv2.destroyAllWindows()

def main():
    parser = argparse.ArgumentParser(description='Face Detection with Age Estimation')
    parser.add_argument('--mode', choices=['camera', 'image'], default='camera')
    parser.add_argument('--image', type=str, help='Image file path')
    
    args = parser.parse_args()
    detector = FaceDetector()
    
    if args.mode == 'camera':
        detector.run_camera()
    elif args.mode == 'image':
        if not args.image:
            print("Error: --image required for image mode")
            return
        detector.process_image(args.image)

if __name__ == "__main__":
    main()