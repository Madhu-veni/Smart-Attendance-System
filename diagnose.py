import sys
import os
import socket

print("--- DIAGNOSTIC START ---")
print(f"Python: {sys.version}")

# 1. Check Imports
try:
    import numpy
    print("[OK] numpy imported")
except ImportError as e:
    print(f"[FAIL] numpy FAILED: {e}")

try:
    import cv2
    print(f"[OK] cv2 imported (Version: {cv2.__version__})")
    try:
        cv2.face.LBPHFaceRecognizer_create()
        print("[OK] cv2.face available")
    except AttributeError:
        print("[FAIL] cv2.face MISSING (Install opencv-contrib-python)")
except ImportError as e:
    print(f"[FAIL] cv2 FAILED: {e}")

# 2. Check Files
files = ["trainer.yml", "haarcascade_frontalface_default.xml", "labels.json", "index.html", "server.py"]
for f in files:
    if os.path.exists(f):
        print(f"[OK] Found {f}")
    else:
        print(f"[FAIL] MISSING {f}")

# 3. Check Port 8080
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
result = sock.connect_ex(('127.0.0.1', 8080))
if result == 0:
    print("[INFO] Port 8080 is IN USE")
else:
    print("[INFO] Port 8080 is FREE")
sock.close()

print("--- DIAGNOSTIC END ---")
