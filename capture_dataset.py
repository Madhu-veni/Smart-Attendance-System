import cv2
import os

# Load Haar Cascade
detector = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")

# Ask for student name
student_name = input("Enter Student Name: ").strip()

dataset_path = "dataset"
student_path = os.path.join(dataset_path, student_name)

# Create folder if not exists
os.makedirs(student_path, exist_ok=True)

cap = cv2.VideoCapture(0)

count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(gray, 1.3, 5)
    
    for (x, y, w, h) in faces:
        count += 1
        face = gray[y:y+h, x:x+w]
        cv2.imwrite(os.path.join(student_path, f"{count}.jpg"), face)
        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
    
    cv2.imshow("Capturing Faces", frame)

    # Stop after 50 images or press 'q'
    if cv2.waitKey(1) & 0xFF == ord('q') or count >= 50:
        break

cap.release()
cv2.destroyAllWindows()
print(f"✅ Saved {count} images in {student_path}")