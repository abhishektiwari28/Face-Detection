import cv2
import sys

def test_camera():
    print("Testing camera availability...")
    
    # Test different camera indices
    for i in range(5):
        print(f"Testing camera index {i}...")
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✓ Camera {i} is working!")
                print(f"  Frame size: {frame.shape}")
                
                # Show a test window
                cv2.imshow(f'Camera {i} Test - Press any key to close', frame)
                cv2.waitKey(2000)  # Show for 2 seconds
                cv2.destroyAllWindows()
                
                cap.release()
                return i
            else:
                print(f"✗ Camera {i} opened but cannot read frames")
        else:
            print(f"✗ Camera {i} not available")
        
        cap.release()
    
    print("No working camera found!")
    return None

def main():
    print("="*50)
    print("CAMERA DIAGNOSTIC TOOL")
    print("="*50)
    
    working_camera = test_camera()
    
    if working_camera is not None:
        print(f"\n✓ Working camera found at index: {working_camera}")
        print("You can now use the web application!")
        
        # Test with face detection
        print("\nTesting with face detection...")
        cap = cv2.VideoCapture(working_camera)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        for i in range(30):  # Test for 30 frames
            ret, frame = cap.read()
            if ret:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                cv2.imshow('Face Detection Test - Press q to quit', frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        cap.release()
        cv2.destroyAllWindows()
        print("✓ Face detection test completed!")
        
    else:
        print("\n✗ No camera available. Troubleshooting tips:")
        print("1. Make sure your camera is connected")
        print("2. Close other applications using the camera (Skype, Teams, etc.)")
        print("3. Check camera permissions in Windows Settings")
        print("4. Try restarting your computer")
        print("5. Update camera drivers")

if __name__ == "__main__":
    main()