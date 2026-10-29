import json
from pathlib import Path

from deepface import DeepFace


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
STUDENT_DIR = PROJECT_ROOT / "storage" / "student_faces"
EMBEDDINGS_FILE = PROJECT_ROOT / "storage" / "face_embeddings.json"

MODEL_NAME = "Facenet512"


def generate_embeddings():
    if not STUDENT_DIR.exists():
        print("Error: Student face folder does not exist.")
        return

    embeddings_data = {}

    print("\n===== FaceAttend AI: Generate Embeddings =====")

    for student_folder in STUDENT_DIR.iterdir():
        if not student_folder.is_dir():
            continue

        student_id = student_folder.name
        image_files = list(student_folder.glob("*.jpg"))

        if not image_files:
            print(f"No images found for {student_id}.")
            continue

        print(f"\nProcessing student: {student_id}")

        student_embeddings = []

        for image_path in image_files:
            try:
                result = DeepFace.represent(
                    img_path=str(image_path),
                    model_name=MODEL_NAME,
                    detector_backend="opencv",
                    enforce_detection=True
                )

                embedding = result[0]["embedding"]
                student_embeddings.append(embedding)

                print(f"Embedding generated: {image_path.name}")

            except Exception as error:
                print(f"Could not process {image_path.name}: {error}")

        if student_embeddings:
            embeddings_data[student_id] = {
                "name": "Novonita" if student_id == "STU001" else student_id,
                "model": MODEL_NAME,
                "embeddings": student_embeddings
            }

            print(
                f"Generated {len(student_embeddings)} embeddings "
                f"for {student_id}."
            )

    if not embeddings_data:
        print("\nNo embeddings were generated.")
        return

    EMBEDDINGS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(EMBEDDINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(embeddings_data, file)

    print(f"\nEmbeddings saved to: {EMBEDDINGS_FILE}")
    print("Embedding generation completed!")


if __name__ == "__main__":
    generate_embeddings()