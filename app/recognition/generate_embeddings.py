import json
from pathlib import Path

from deepface import DeepFace


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STUDENT_DIR = PROJECT_ROOT / "storage" / "student_faces"
EMBEDDINGS_FILE = PROJECT_ROOT / "storage" / "face_embeddings.json"

MODEL_NAME = "Facenet512"

# Student names
STUDENT_NAMES = {
    "STU001": "Novonita",
    "STU003": "SNEHA",
    "STU004": "SHREYA"
}


def generate_embeddings():

    if not STUDENT_DIR.exists():
        print("Student face folder does not exist.")
        return

    # Preserve existing names wherever possible
    existing_data = {}

    if EMBEDDINGS_FILE.exists():
        with open(EMBEDDINGS_FILE, "r", encoding="utf-8") as file:
            existing_data = json.load(file)

    embeddings_data = {}

    print("\n===== FaceAttend AI: Generate Embeddings =====")

    for student_folder in sorted(STUDENT_DIR.iterdir()):

        if not student_folder.is_dir():
            continue

        student_id = student_folder.name

        image_files = list(student_folder.glob("*.jpg"))

        if not image_files:
            print(f"No images found for {student_id}.")
            continue

        student_name = STUDENT_NAMES.get(
            student_id,
            existing_data.get(student_id, {}).get("name", student_id)
        )

        print(f"\nProcessing: {student_name} ({student_id})")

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

                print(f"Successfully processed: {image_path.name}")

            except Exception as error:
                print(f"Failed: {image_path.name}")
                print("Reason:", error)

        if student_embeddings:

            embeddings_data[student_id] = {
                "name": student_name,
                "model": MODEL_NAME,
                "embeddings": student_embeddings
            }

            print(
                f"Generated {len(student_embeddings)} embeddings "
                f"for {student_name}."
            )

        else:
            print(f"No valid embeddings generated for {student_id}.")

    if not embeddings_data:
        print("No embeddings generated. Existing file preserved.")
        return

    # Save updated embeddings
    with open(EMBEDDINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(embeddings_data, file, indent=4)

    print("\n===================================")
    print("EMBEDDINGS GENERATED SUCCESSFULLY!")
    print("===================================")

    for student_id, data in embeddings_data.items():
        print(
            student_id,
            "|",
            data["name"],
            "| Images:",
            len(data["embeddings"])
        )


if __name__ == "__main__":
    generate_embeddings()