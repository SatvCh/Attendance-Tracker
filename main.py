import cv2
import face_recognition
import sqlite3
import json
import os
from datetime import datetime


# Function to initialize the database
def initialize_database(attendance_database):
    conn = sqlite3.connect(attendance_database)
    cursor = conn.cursor()
    
    # Create tables if they don't already exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            face_encoding TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS unknown_faces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            face_image_path TEXT NOT NULL,
            face_encoding TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()


# Function to mark attendance and save unknown faces
def mark_attendance(attendance_database):
    conn = sqlite3.connect(attendance_database)
    cursor = conn.cursor()

    # Directory to save unknown face images
    unknown_faces_dir = "unknown_faces"

    # Ensure the directory exists
    if not os.path.exists(unknown_faces_dir):
        os.makedirs(unknown_faces_dir)

    # Initialize the video capture
    video_capture = cv2.VideoCapture(0)

    # Variables to manage timing
    last_record_time = None
    record_delay = 3  # Delay in seconds

    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("Error: Unable to access the camera.")
            break

        # Load known face encodings from the database
        cursor.execute("SELECT name, face_encoding FROM students")
        known_face_encodings = []
        known_face_names = []

        for row in cursor.fetchall():
            name, encoding = row
            known_face_names.append(name)
            known_face_encodings.append(json.loads(encoding))  # Safely decode JSON string to list

        # Detect faces in the current frame
        face_locations = face_recognition.face_locations(frame)
        face_encodings = face_recognition.face_encodings(frame, face_locations)

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
            name = "Unknown"

            if True in matches:
                first_match_index = matches.index(True)
                name = known_face_names[first_match_index]
                current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # Check if it's time to log the record (3 seconds delay)
                if last_record_time is None or (datetime.now() - last_record_time).seconds >= record_delay:
                    cursor.execute("SELECT * FROM attendance WHERE name = ? AND date = ?", (name, current_datetime))
                    if cursor.fetchone() is None:
                        cursor.execute("INSERT INTO attendance (name, date) VALUES (?, ?)", (name, current_datetime))
                        conn.commit()
                        print(f"Attendance marked for {name} on {current_datetime}")
                        last_record_time = datetime.now()  # Update last record time

            else:
                # Handle unknown face recording
                current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                file_name = f"unknown_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                file_path = os.path.join(unknown_faces_dir, file_name)

                # Save the cropped face image
                unknown_face_image = frame[top:bottom, left:right]
                cv2.imwrite(file_path, unknown_face_image)

                # Log the unknown face in the database
                cursor.execute("INSERT INTO unknown_faces (face_image_path, face_encoding, date) VALUES (?, ?, ?)",
                               (file_path, json.dumps(face_encoding.tolist()), current_datetime))
                conn.commit()
                print(f"Unknown face saved as {file_path} on {current_datetime}")
                last_record_time = datetime.now()  # Update last record time

            # Draw a rectangle around the face
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            # Display the name below the rectangle
            cv2.putText(frame, name, (left, bottom + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

        # Display the frame
        cv2.imshow('Video', frame)

        # Break the loop on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release resources
    video_capture.release()
    cv2.destroyAllWindows()
    conn.close()


# Function to load student data into the database
def load_student_data(attendance_database, student_data):
    conn = sqlite3.connect(attendance_database)
    cursor = conn.cursor()

    for student in student_data:
        image_path = student["image_path"]
        print(f"Processing image: {image_path}")

        # Check if the image exists
        if not os.path.exists(image_path):
            print(f"Error: Image not found at {image_path}")
            continue

        try:
            # Load the image
            image = face_recognition.load_image_file(image_path)

            # Encode the face features
            face_encoding = face_recognition.face_encodings(image)
            if not face_encoding:
                print(f"Error: No face detected in {image_path}")
                continue

            # Store the encoded face and student information in the database
            encoded_face = json.dumps(face_encoding[0].tolist())  # Convert to JSON string
            cursor.execute("INSERT INTO students (name, face_encoding) VALUES (?, ?)",
                           (student["name"], encoded_face))
        except Exception as e:
            print(f"Error processing {image_path}: {e}")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    # Create or connect to the database
    attendance_database = "attendance_database.db"
    initialize_database(attendance_database)

    # Student data with names and image file paths
    student_data = [
        {"name": "satvik", "image_path": r"C:\Users\satvi\Documents\miniprojecct-main\student_data\satvik\satvik.jpg"},
        {"name": "shashwat", "image_path": r"C:\Users\satvi\Documents\miniprojecct-main\student_data\shashwat\shashwat.jpg"}
    ]

    # Load student data into the database
    load_student_data(attendance_database, student_data)

    # Start the attendance marking process
    mark_attendance(attendance_database)