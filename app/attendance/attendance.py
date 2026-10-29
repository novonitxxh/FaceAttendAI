import csv
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ATTENDANCE_DIR = PROJECT_ROOT / "storage" / "attendance"
ATTENDANCE_FILE = ATTENDANCE_DIR / "attendance.csv"


def mark_attendance(student_id, student_name):
    """
    Record a student's attendance once per day.
    """

    ATTENDANCE_DIR.mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")

    file_exists = ATTENDANCE_FILE.exists()

    # Create the CSV file and header if it doesn't exist.
    if not file_exists:
        with open(
            ATTENDANCE_FILE,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow([
                "Student ID",
                "Student Name",
                "Date",
                "Time"
            ])

    # Prevent duplicate attendance for the same student on the same day.
    with open(
        ATTENDANCE_FILE,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            if (
                row["Student ID"] == student_id
                and row["Date"] == today
            ):
                return False

    # Add a new attendance record.
    with open(
        ATTENDANCE_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow([
            student_id,
            student_name,
            today,
            current_time
        ])

    print(
        f"Attendance marked: {student_name} "
        f"({student_id}) at {current_time}"
    )

    return True