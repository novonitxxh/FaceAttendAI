
import json
import time
from pathlib import Path

import cv2
import numpy as np
from deepface import DeepFace

from app.recognition.detector import FaceDetector
from app.attendance.attendance import mark_attendance


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
EMBEDDINGS_FILE = PROJECT_ROOT / "storage" / "face_embeddings.json"

MODEL_NAME = "Facenet512"
DISTANCE_THRESHOLD = 0.80
RECOGNITION_INTERVAL = 1.0


def load_embeddings():
    if not EMBEDDINGS_FILE.exists():
        raise FileNotFoundError(
            f"Embeddings file not found: {EMBEDDINGS_FILE}"
        )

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


def find_matching_student(face_embedding, registered_students):
    best_match = None
    best_distance = float("inf")

    for student_id, student_data in registered_students.items():
        for saved_embedding in student_data.get("embeddings", []):
            distance = cosine_distance(
                face_embedding,
                saved_embedding
            )

            if distance < best_distance:
                best_distance = distance

                best_match = {
                    "student_id": student_id,
                    "name": student_data.get("name", student_id),
                    "distance": distance,
                }

    if best_match and best_distance < DISTANCE_THRESHOLD:
        return best_match

    return None


def main():
    print("\n===== FaceAttend AI: Live Recognition =====")

    registered_students = load_embeddings()

    if not registered_students:
        print("No registered students found.")
        return

    detector = FaceDetector()

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Registered students:", len(registered_students))
    print("Press Q to exit.")

    last_recognition_time = 0
    displayed_name = "Checking..."
    displayed_student_id = ""

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Could not read webcam frame.")
                break

            faces = detector.detect_faces(frame)

            if len(faces) == 1:
                x, y, width, height = map(int, faces[0])

                current_time = time.time()

                if (
                    current_time - last_recognition_time
                    >= RECOGNITION_INTERVAL
                ):
                    last_recognition_time = current_time

                    try:
                        # Use the face already detected by OpenCV.
                        face_crop = frame[
                            y:y + height,
                            x:x + width
                        ]

                        if face_crop.size == 0:
                            raise ValueError("The detected face crop is empty.")

                        # Generate a facial embedding.
                        result = DeepFace.represent(
                            img_path=face_crop,
                            model_name=MODEL_NAME,
                            detector_backend="skip",
                            enforce_detection=False,
                        )

                        if result:
                            face_embedding = result[0]["embedding"]

                            match = find_matching_student(
                                face_embedding,
                                registered_students,
                            )

                            if match:
                                displayed_name = match["name"]
                                displayed_student_id = match["student_id"]

                                print(
                                    f"Match: {displayed_name} "
                                    f"({displayed_student_id}) | "
                                    f"Distance: {match['distance']:.4f}"
                                )

                                # Record attendance for the recognized student.
                                attendance_marked = mark_attendance(
                                    displayed_student_id,
                                    displayed_name
                                )

                                if attendance_marked:
                                    print(
                                        f"Attendance recorded for "
                                        f"{displayed_name}."
                                    )
                                else:
                                    print(
                                        f"{displayed_name} is already "
                                        f"marked present today."
                                    )

                            else:
                                displayed_name = "Unknown"
                                displayed_student_id = ""

                                print("Unknown face detected.")

                        else:
                            displayed_name = "Recognition failed"
                            displayed_student_id = ""

                    except Exception as error:
                        displayed_name = "Recognition error"
                        displayed_student_id = ""

                        print("Recognition error:", error)

                # Draw the face detection rectangle.
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + width, y + height),
                    (0, 255, 0),
                    2,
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
                    (0, 255, 0),
                    2,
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
                    2,
                )

            cv2.imshow("FaceAttend AI - Live Recognition", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()

        print("Live recognition stopped.")


if __name__ == "__main__":
    main()

