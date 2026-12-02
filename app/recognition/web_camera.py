
import json
import time
import threading
from pathlib import Path

import cv2
import numpy as np
from deepface import DeepFace

from app.recognition.detector import FaceDetector
from app.attendance.attendance import mark_attendance


PROJECT_ROOT = Path(__file__).resolve().parents[2]
EMBEDDINGS_FILE = PROJECT_ROOT / "storage" / "face_embeddings.json"

MODEL_NAME = "Facenet512"
DISTANCE_THRESHOLD = 0.80
RECOGNITION_INTERVAL = 1.0

stop_event = threading.Event()
stop_event.set()


def load_embeddings():
    if not EMBEDDINGS_FILE.exists():
        raise FileNotFoundError("Face embeddings file not found.")

    with open(EMBEDDINGS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def cosine_distance(first, second):
    first = np.asarray(first, dtype=np.float64)
    second = np.asarray(second, dtype=np.float64)

    denominator = np.linalg.norm(first) * np.linalg.norm(second)

    if denominator == 0:
        return float("inf")

    similarity = np.dot(first, second) / denominator

    return float(1.0 - similarity)


def find_matching_student(face_embedding, students):

    best_match = None
    best_distance = float("inf")

    for student_id, student_data in students.items():

        for saved_embedding in student_data.get("embeddings", []):

            distance = cosine_distance(face_embedding, saved_embedding)

            if distance < best_distance:
                best_distance = distance

                best_match = {
                    "student_id": student_id,
                    "name": student_data.get("name", student_id),
                    "distance": distance
                }

    if best_match and best_distance < DISTANCE_THRESHOLD:
        return best_match

    return None


def generate_frames():

    camera = None

    try:
        students = load_embeddings()

        if not students:
            print("No registered students found.")
            return

        detector = FaceDetector()

        camera = cv2.VideoCapture(0)

        if not camera.isOpened():
            print("Could not open webcam.")
            return

        last_recognition_time = 0
        displayed_name = "Waiting for face..."
        displayed_student_id = ""

        print("Webcam recognition started.")

        while not stop_event.is_set():

            success, frame = camera.read()

            if not success:
                break

            faces = detector.detect_faces(frame)

            if len(faces) == 1:

                x, y, width, height = map(int, faces[0])

                current_time = time.time()

                if current_time - last_recognition_time >= RECOGNITION_INTERVAL:

                    last_recognition_time = current_time

                    try:
                        face_crop = frame[
                            y:y + height,
                            x:x + width
                        ]

                        if face_crop.size == 0:
                            raise ValueError("Empty face crop.")

                        result = DeepFace.represent(
                            img_path=face_crop,
                            model_name=MODEL_NAME,
                            detector_backend="skip",
                            enforce_detection=False
                        )

                        if result:

                            embedding = result[0]["embedding"]

                            match = find_matching_student(
                                embedding,
                                students
                            )

                            if match:

                                displayed_name = match["name"]
                                displayed_student_id = match["student_id"]

                                print(
                                    f"Recognized: {displayed_name} "
                                    f"({displayed_student_id})"
                                )

                                marked = mark_attendance(
                                    displayed_student_id,
                                    displayed_name
                                )

                                if marked:
                                    print("Attendance recorded.")

                            else:
                                displayed_name = "Unknown"
                                displayed_student_id = ""

                        else:
                            displayed_name = "Recognition failed"

                    except Exception as error:
                        displayed_name = "Recognition error"
                        displayed_student_id = ""
                        print("Recognition error:", error)

                color = (0, 255, 0)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + width, y + height),
                    color,
                    2
                )

                label = displayed_name

                if displayed_student_id:
                    label += f" ({displayed_student_id})"

                cv2.putText(
                    frame,
                    label,
                    (x, max(y - 10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    color,
                    2
                )

            else:

                displayed_name = (
                    "No face detected"
                    if len(faces) == 0
                    else "Multiple faces detected"
                )

                displayed_student_id = ""

                cv2.putText(
                    frame,
                    displayed_name,
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

            success, buffer = cv2.imencode(".jpg", frame)

            if not success:
                continue

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + buffer.tobytes()
                + b"\r\n"
            )

    except Exception as error:
        print("Webcam error:", error)

    finally:

        if camera is not None:
            camera.release()

        print("Webcam stopped.")


def start_camera():
    stop_event.clear()


def stop_camera():
    stop_event.set()
