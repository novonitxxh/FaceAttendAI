
from flask import Flask, render_template, jsonify, Response
import csv
from pathlib import Path
from datetime import datetime

from app.recognition.web_camera import (
    generate_frames,
    start_camera,
    stop_camera,
    stop_event
)

app = Flask(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent

ATTENDANCE_FILE = (
    PROJECT_ROOT / "storage" / "attendance" / "attendance.csv"
)

STUDENT_FOLDER = PROJECT_ROOT / "storage" / "student_faces"


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/attendance")
def get_attendance():

    records = []

    if ATTENDANCE_FILE.exists():
        with open(ATTENDANCE_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            records = list(reader)

    today = datetime.now().strftime("%Y-%m-%d")

    present_today = sum(
        1 for record in records
        if record.get("Date") == today
    )

    return jsonify({
        "records": records[-10:][::-1],
        "present_today": present_today
    })


@app.route("/api/students")
def get_students():

    students = []

    if STUDENT_FOLDER.exists():

        for folder in STUDENT_FOLDER.iterdir():

            if folder.is_dir():

                students.append({
                    "student_id": folder.name,
                    "name": (
                        "Novonita"
                        if folder.name == "STU001"
                        else folder.name
                    )
                })

    return jsonify({
        "total_students": len(students),
        "students": students
    })


@app.route("/start_recognition", methods=["POST"])
def start_recognition():

    start_camera()

    return jsonify({
        "status": "started",
        "message": "Face recognition started."
    })


@app.route("/stop_recognition", methods=["POST"])
def stop_recognition():

    stop_camera()

    return jsonify({
        "status": "stopped",
        "message": "Face recognition stopped."
    })


@app.route("/video_feed")
def video_feed():

    if stop_event.is_set():
        return jsonify({"error": "Recognition is not running."}), 409

    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


if __name__ == "__main__":
    app.run(debug=False, threaded=True)
