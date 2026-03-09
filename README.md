The Face Recognition Attendance System is designed as an automated solution to record attendance using facial recognition technology. Instead of manual attendance marking, the system uses a webcam to capture live images or group photos of students and processes them using computer vision and machine learning techniques.

The project is developed using Python and OpenCV, where OpenCV is used for face detection and recognition. The system detects multiple faces from a group photo or live camera feed, identifies each person, and automatically records their attendance.

This approach makes attendance faster, contactless, and more accurate compared to traditional manual methods.

✨ Key Features

📷 Detects multiple faces from group photos
🤖 Face recognition using machine learning
🧑‍🤝‍🧑 Identifies multiple students at the same time
📝 Automatic attendance marking
⏰ Records name, date, and time
🚫 Prevents duplicate attendance entries

🛠️ Technologies Used

🐍 Python

👁️ OpenCV

🔢 NumPy

🧠 LBPH Face Recognizer

📄 CSV File for Attendance Storage

⚙️ System Workflow
1️⃣ Dataset Creation

During the dataset creation phase, multiple facial images of each student are captured using a webcam and stored in a structured folder format such as:

dataset/StudentName/

Each folder represents a unique individual, and the images are labeled using the person's name or ID.
This dataset is required for training the face recognition model.

2️⃣ Face Detection

Face detection is performed using the Haar Cascade Classifier provided by OpenCV.

Captured image frames are converted into grayscale.

The Haar Cascade algorithm scans each frame.

It detects faces by identifying facial features.

A bounding box is drawn around each detected face.

At this stage, the system only detects faces but does not identify the person.

3️⃣ Model Training

After collecting sufficient images, the system enters the training phase.

The system uses the LBPH (Local Binary Pattern Histogram) algorithm for face recognition.

During training:

All images are converted to grayscale.

Images are transformed into numerical feature vectors.

The LBPH algorithm learns local facial texture patterns.

The trained model is stored as:

trainer.yml

The label mapping is stored in:

labels.json

This file connects face IDs to student names.

4️⃣ Live Face Recognition

During recognition:

The webcam continuously captures live video frames or group photos.

The system detects multiple faces in real time.

Each detected face is passed to the trained LBPH model.

The model compares the live face with stored patterns and returns:

Predicted Name

Confidence Score

If the confidence score is within the threshold:
✅ The person is recognized

Otherwise:
❌ The system labels the face as Unknown

5️⃣ Attendance Recording

Once a face is recognized, the attendance module records:

Student Name

Date

Time

The data is stored in a CSV file.

Before recording attendance, the system checks whether the student has already been marked on the same day to prevent duplicate entries.

📂 Project Structure
Smart-Attendance-System
│
├── dataset/            📁 Student face images
├── trainer.yml         🧠 Trained recognition model
├── labels.json         🏷️ ID to name mapping
├── attendance.csv      📝 Attendance records
├── train.py            ⚙️ Model training
├── recognize.py        👤 Face recognition
└── README.md           📄 Project documentation
🎯 Applications

🏫 Schools and Colleges
🏢 Office Attendance Systems
👨‍💼 Employee Attendance Tracking
📊 Automated Classroom Management

✅ Advantages

✔️ Contactless attendance system
✔️ Detects multiple faces in a group photo
✔️ Reduces manual work
✔️ Prevents fake attendance
✔️ Fast and efficient
