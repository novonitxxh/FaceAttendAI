import cv2
import re
from pathlib import Path
from datetime import datetime

from app.recognition.detector import FaceDetector


# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
STORAGE_DIR = PROJECT_ROOT / "storage" / "student_faces"


def register_student():
    print("\n===== FaceAttend AI: Student Registration =====\n")

    student_id = input("Enter Student ID: ").strip()
    student_name = input("Enter Student Name: ").strip()

    # Validate input
    if not student_id or not student_name:
        print("Error: Student ID and name are required.")
        return

    # Prevent unsafe folder names
    if not re.fullmatch(r"[A-Za-z0-9_-]+", student_id):
        print("Error: Use only letters, numbers, underscores, or hyphens in the ID.")
        return

    # Create student-specific storage
    student_dir = STORAGE_DIR / student_id
    student_dir.mkdir(parents=True, exist_ok=True)

    detector = FaceDetector()
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Could not access the webcam.")
        return

    saved_count = 0
    required_images = 5

    print(f"\nRegistering: {student_name} ({student_id})")
    print("Look at the camera and move your head slightly between captures.")
    print("Press SPACE to save an image when exactly one face is detected.")
    print("Press Q to cancel.\n")

    try:
        while saved_count < required_images:
            success, frame = camera.read()

            if not success:
                print("Error: Could not read camera frame.")
                break

            faces = detector.detect_faces(frame)

            if len(faces) == 1:
                detector.draw_faces(frame, faces)
                status = "One face detected - press SPACE to capture"
            elif len(faces) == 0:
                status = "No face detected"
            else:
                status = "Multiple faces detected - only one person should be visible"

            cv2.putText(
                frame,
                status,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 0) if len(faces) == 1 else (0, 0, 255),
                2,
            )

            cv2.putText(
                frame,
                f"Images saved: {saved_count}/{required_images}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2,
            )

            cv2.imshow("FaceAttend AI - Student Registration", frame)
            key = cv2.waitKey(10) & 0xFF
            print("Key pressed:", key) if key != 255 else None

            if key == ord("q"):
                print("Registration cancelled.")
                break

            if key == 32 and len(faces) == 1:
                x, y, width, height = map(int, faces[0])

                # Save a crop containing the detected face
                face_image = frame[y:y + height, x:x + width]

                if face_image.size == 0:
                    print("Could not crop the face. Try again.")
                    continue

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                image_path = student_dir / f"{timestamp}.jpg"

                if cv2.imwrite(str(image_path), face_image):
                    saved_count += 1
                    print(f"Saved image {saved_count}/{required_images}")
                else:
                    print("Could not save the image. Try again.")

        if saved_count == required_images:
            print(f"\nRegistration images captured for {student_name}.")
            print(f"Images saved in: {student_dir}")
            print("Note: Face recognition and database registration are separate next steps.")

    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    register_student()