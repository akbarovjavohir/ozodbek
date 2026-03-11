import base64
import json
import os
from datetime import datetime
from io import BytesIO
from typing import Dict, List, Optional, Tuple

import face_recognition
import numpy as np
from flask import Flask, jsonify, render_template, request
from openpyxl import Workbook, load_workbook
from PIL import Image

app = Flask(__name__)

DATA_DIR = "data"
STUDENTS_FILE = os.path.join(DATA_DIR, "students.json")
ATTENDANCE_FILE = os.path.join(DATA_DIR, "attendance.xlsx")


# -------------------------
# Utilities
# -------------------------

def ensure_data_files() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, "w", encoding="utf-8") as f:
            json.dump({"students": []}, f, ensure_ascii=False, indent=2)

    if not os.path.exists(ATTENDANCE_FILE):
        wb = Workbook()
        ws = wb.active
        ws.title = "Log"
        ws.append(["Sana", "Student ID", "Ism", "Sinf", "Kelgan vaqt", "Ketgan vaqt"])
        wb.save(ATTENDANCE_FILE)


def decode_base64_image(data_url: str) -> np.ndarray:
    """Convert base64 data URL from browser to RGB numpy array."""
    if "," in data_url:
        _, encoded = data_url.split(",", 1)
    else:
        encoded = data_url

    image_bytes = base64.b64decode(encoded)
    pil_image = Image.open(BytesIO(image_bytes)).convert("RGB")
    return np.array(pil_image)


def get_face_encoding(rgb_image: np.ndarray) -> Optional[np.ndarray]:
    face_locations = face_recognition.face_locations(rgb_image)
    if len(face_locations) != 1:
        return None

    encodings = face_recognition.face_encodings(rgb_image, face_locations)
    return encodings[0] if encodings else None


def load_students() -> List[Dict]:
    with open(STUDENTS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("students", [])


def save_students(students: List[Dict]) -> None:
    with open(STUDENTS_FILE, "w", encoding="utf-8") as f:
        json.dump({"students": students}, f, ensure_ascii=False, indent=2)


def find_matching_student(encoding: np.ndarray, tolerance: float = 0.45) -> Tuple[Optional[Dict], Optional[float]]:
    students = load_students()
    if not students:
        return None, None

    known_encodings = [np.array(s["encoding"], dtype=np.float32) for s in students]
    distances = face_recognition.face_distance(known_encodings, encoding)
    best_idx = int(np.argmin(distances))
    best_distance = float(distances[best_idx])

    if best_distance <= tolerance:
        return students[best_idx], best_distance
    return None, best_distance


def upsert_attendance(student: Dict, action: str) -> None:
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    wb = load_workbook(ATTENDANCE_FILE)
    ws = wb["Log"]

    found_row = None
    for row in range(2, ws.max_row + 1):
        d = ws.cell(row=row, column=1).value
        student_id = ws.cell(row=row, column=2).value
        if d == date_str and student_id == student["id"]:
            found_row = row
            break

    if found_row is None:
        ws.append([date_str, student["id"], student["name"], student["class"], "", ""])
        found_row = ws.max_row

    if action == "arrival":
        ws.cell(row=found_row, column=5, value=time_str)
    elif action == "departure":
        ws.cell(row=found_row, column=6, value=time_str)

    wb.save(ATTENDANCE_FILE)


# -------------------------
# Routes
# -------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.post("/register")
def register_student():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    class_name = (payload.get("class") or "").strip()
    image_data = payload.get("image")

    if not name or not class_name or not image_data:
        return jsonify({"ok": False, "message": "Ism, sinf va rasm majburiy."}), 400

    try:
        rgb_image = decode_base64_image(image_data)
        encoding = get_face_encoding(rgb_image)
    except Exception as exc:
        return jsonify({"ok": False, "message": f"Rasmni qayta ishlashda xatolik: {exc}"}), 400

    if encoding is None:
        return jsonify({"ok": False, "message": "Rasmda aynan 1 ta yuz bo'lishi kerak."}), 400

    students = load_students()
    new_id = f"STU{len(students) + 1:04d}"

    students.append(
        {
            "id": new_id,
            "name": name,
            "class": class_name,
            "encoding": encoding.tolist(),
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
    )
    save_students(students)

    return jsonify({"ok": True, "message": f"{name} muvaffaqiyatli qo'shildi.", "student_id": new_id})


@app.post("/attendance")
def mark_attendance():
    payload = request.get_json(silent=True) or {}
    image_data = payload.get("image")
    action = payload.get("action")

    if action not in {"arrival", "departure"}:
        return jsonify({"ok": False, "message": "Action faqat arrival yoki departure bo'lishi kerak."}), 400

    if not image_data:
        return jsonify({"ok": False, "message": "Rasm yuborilmadi."}), 400

    try:
        rgb_image = decode_base64_image(image_data)
        encoding = get_face_encoding(rgb_image)
    except Exception as exc:
        return jsonify({"ok": False, "message": f"Rasmni qayta ishlashda xatolik: {exc}"}), 400

    if encoding is None:
        return jsonify({"ok": False, "message": "Rasmda aynan 1 ta yuz bo'lishi kerak."}), 400

    student, distance = find_matching_student(encoding)

    if student is None:
        return jsonify(
            {
                "ok": False,
                "message": "O'quvchi topilmadi. Avval ro'yxatdan o'tkazing.",
                "distance": distance,
            }
        ), 404

    upsert_attendance(student, action)

    action_text = "keldi" if action == "arrival" else "ketdi"
    return jsonify(
        {
            "ok": True,
            "message": f"{student['name']} ({student['class']}) {action_text} deb qayd etildi.",
            "student": {"id": student["id"], "name": student["name"], "class": student["class"]},
            "distance": distance,
        }
    )


if __name__ == "__main__":
    ensure_data_files()
    app.run(debug=True)
