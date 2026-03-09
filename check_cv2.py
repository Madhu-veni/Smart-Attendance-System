import cv2
import sys

try:
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    print("SUCCESS: LBPHFaceRecognizer_create exists")
except AttributeError:
    print("ERROR: cv2.face module not found. Install opencv-contrib-python.")
except Exception as e:
    print(f"ERROR: {e}")
