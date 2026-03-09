def recognize_student():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("trainer.yml")
    labels = np.load("labels.npy", allow_pickle=True).item()

    cam = cv2.VideoCapture(0)
    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    ret, img = cam.read()
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(gray, 1.3, 5)

    cam.release()

    for (x,y,w,h) in faces:
        label, confidence = recognizer.predict(gray[y:y+h, x:x+w])
        if confidence < 70:
            return labels[label]

    return None
