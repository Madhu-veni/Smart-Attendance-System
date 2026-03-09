import cv2
import sys
import os
import json
import numpy as np

def recognize(image_path):
    if not os.path.exists(image_path):
        print(json.dumps({"error": "Image file not found"}))
        return

    # Load resources
    if not os.path.exists("trainer.yml"):
        print(json.dumps({"error": "trainer.yml not found. Please train the model first."}))
        return
    
    if not os.path.exists("labels.json"):
         print(json.dumps({"error": "labels.json not found."}))
         return

    # Load recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("trainer.yml")

    # Load labels
    with open("labels.json", "r") as f:
        label_map = json.load(f)
    # Invert map: ID -> Name
    id_to_name = {v: k for k, v in label_map.items()}

    # Load Detector
    cascade_path = "haarcascade_frontalface_default.xml"
    if not os.path.exists(cascade_path):
        # Fallback to opencv data if local file missing, but better to enforce local match
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    
    detector = cv2.CascadeClassifier(cascade_path)

    # Read Image
    img = cv2.imread(image_path)
    if img is None:
        print(json.dumps({"error": "Failed to read image"}))
        return

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(20, 20))

    attendance_list = []

    for (x, y, w, h) in faces:
        id_num, confidence = recognizer.predict(gray[y:y+h, x:x+w])
        
        # LBPH confidence: 0 is perfect match, >100 is bad. 
        # Usually < 50-60 is good match.
        # Let's verify what the previous code did. 
        # The capture script didn't verify, but typically we want confidence < 100.
        
        # LBPH confidence: Lower is better. 
        # < 100 is a rough threshold. we'll relax it to 140 to detect clearer matches properly.
        if confidence < 140:
            name = id_to_name.get(id_num, "Unknown")
            # Score formula: map 0..140 to 100..0%
            conf_percent =  max(0, 100 - (confidence * 100 / 140))
        else:
            name = "Unknown"
            conf_percent = max(0, 100 - confidence)

        attendance_list.append({
            "name": name,
            "confidence": round(conf_percent, 2),
            "id": int(id_num)
        })

    # Sort by confidence
    attendance_list.sort(key=lambda x: x["confidence"], reverse=True)
    
    result = {
        "success": True,
        "count": len(attendance_list),
        "attendance_list": attendance_list
    }
    sys.stdout.write(json.dumps(result))
    sys.stdout.flush()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No image path provided"}))
    else:
        recognize(sys.argv[1])