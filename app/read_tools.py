from typing import Any

from app.auth import get_authorized_students, authorize_student
from app.errors import ToolError
from app.storage import storage


def require_string(args: dict, key: str) -> str:
    value = args.get(key)

    if not isinstance(value, str) or not value.strip():
        raise ToolError("invalid_request", f"'{key}' is required.")

    return value.strip()


def normalize_id(value: Any) -> str:
    return str(value).strip().upper()


def list_students(caller_id: str, role: str) -> dict:
    allowed_ids = get_authorized_students(caller_id, role)

    students = [
        {
            "student_id": student["student_id"],
            "name": student.get("name", "").strip(),
            "grade": student.get("grade"),
            "coach_id": student.get("coach_id"),
            "status": student.get("status"),
        }
        for student in storage.get("students")
        if student["student_id"] in allowed_ids
    ]

    return {"students": students}


def get_roadmap(caller_id: str, role: str, args: dict) -> dict:
    student_id = require_string(args, "student_id")
    student = authorize_student(caller_id, role, student_id)

    roadmap = next(
        (
            item
            for item in storage.get("roadmaps")
            if normalize_id(item.get("student_id")) == student["student_id"]
        ),
        None,
    )

    if not roadmap:
        raise ToolError("not_found", "Roadmap not found.")

    return {"roadmap": roadmap}


def list_sessions(caller_id: str, role: str, args: dict) -> dict:
    student_id = require_string(args, "student_id")
    student = authorize_student(caller_id, role, student_id)

    sessions = []

    for session in storage.get("sessions"):
        if normalize_id(session.get("student_id")) != student["student_id"]:
            continue

        sessions.append(
            {
                "session_id": session.get("session_id"),
                "student_id": student["student_id"],
                "type": session.get("type"),
                "mentor_name": session.get("mentor_name"),
                "start": session.get("start"),
                "duration_min": session.get("duration_min"),
                "status": session.get("status"),
                "summary": session.get("summary_for_family"),
            }
        )

    return {"sessions": sessions}


def get_progress(caller_id: str, role: str, args: dict) -> dict:
    student_id = require_string(args, "student_id")
    student = authorize_student(caller_id, role, student_id)

    entries = []

    for entry in storage.get("progress_logs"):
        if normalize_id(entry.get("student_id")) != student["student_id"]:
            continue

        entries.append(
            {
                "log_id": entry.get("log_id"),
                "student_id": student["student_id"],
                "date": entry.get("date"),
                "text": entry.get("text"),
            }
        )

    return {"entries": entries}
