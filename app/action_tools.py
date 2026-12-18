from datetime import datetime
from zoneinfo import ZoneInfo

from app.auth import authorize_student
from app.errors import ToolError
from app.storage import storage
from uuid import uuid4

def reschedule_session(caller_id: str, role: str, args: dict) -> dict:
    session_id = args.get("session_id")
    new_start = args.get("new_start")

    if not isinstance(session_id, str) or not session_id.strip():
        raise ToolError("invalid_request", "'session_id' is required.")

    if not isinstance(new_start, str) or not new_start.strip():
        raise ToolError("invalid_request", "'new_start' is required.")

    sessions = storage.get("sessions")

    session = next(
        (s for s in sessions if s.get("session_id") == session_id.strip()),
        None,
    )

    if not session:
        raise ToolError("not_found", "Session not found.")

    authorize_student(caller_id, role, session["student_id"])

    if session.get("status") != "scheduled":
        raise ToolError(
            "invalid_request", "Only scheduled sessions can be rescheduled."
        )

    try:
        requested_time = datetime.fromisoformat(new_start)
        if requested_time.tzinfo is None:
            raise ValueError
    except ValueError:
        raise ToolError(
            "invalid_request",
            "Use an ISO 8601 datetime with a timezone offset.",
        )

    meta = storage.get("meta")
    reference_time = datetime.fromisoformat(meta["now"])

    if requested_time <= reference_time:
        raise ToolError("invalid_request", "New session time must be in the future.")

    old_start = session.get("start")

    session["start"] = requested_time.isoformat()

    try:
        storage.save("sessions")
        storage.append_action(
            {
                "action": "reschedule_session",
                "caller_id": caller_id,
                "role": role,
                "session_id": session_id,
                "old_start": old_start,
                "new_start": session["start"],
                "timestamp": meta["now"],
            }
        )
    except Exception:
        session["start"] = old_start
        storage.save("sessions")
        raise ToolError("invalid_request", "Could not save the rescheduled session.")

    return {
        "session": {
            "session_id": session.get("session_id"),
            "student_id": session.get("student_id"),
            "type": session.get("type"),
            "mentor_name": session.get("mentor_name"),
            "start": session.get("start"),
            "duration_min": session.get("duration_min"),
            "status": session.get("status"),
            "summary": session.get("summary_for_family"),
        }
    }


def escalate_to_coach(caller_id: str, role: str, args: dict) -> dict:
    student_id = args.get("student_id")
    reason = args.get("reason")

    if not isinstance(student_id, str) or not student_id.strip():
        raise ToolError("invalid_request", "'student_id' is required.")

    if not isinstance(reason, str) or not reason.strip():
        raise ToolError("invalid_request", "'reason' is required.")

    student = authorize_student(caller_id, role, student_id.strip())

    coach_id = student.get("coach_id")

    if not coach_id:
        raise ToolError("not_found", "No coach is assigned to this student.")

    task = {
        "task_id": f"TASK-{uuid4().hex[:8].upper()}",
        "student_id": student["student_id"],
        "coach_id": coach_id,
        "reason": reason.strip(),
    }

    storage.append_action(
        {
            "action": "escalate_to_coach",
            "caller_id": caller_id,
            "role": role,
            "task": task,
            "timestamp": storage.get("meta")["now"],
        }
    )

    return {"task": task}


def log_feedback(caller_id: str, role: str, args: dict) -> dict:
    student_id = args.get("student_id")
    feedback_text = args.get("feedback")

    if not isinstance(student_id, str) or not student_id.strip():
        raise ToolError("invalid_request", "'student_id' is required.")

    if not isinstance(feedback_text, str) or not feedback_text.strip():
        raise ToolError("invalid_request", "'feedback' is required.")

    student = authorize_student(caller_id, role, student_id.strip())

    feedback = {
        "feedback_id": f"FB-{uuid4().hex[:8].upper()}",
        "student_id": student["student_id"],
        "feedback": feedback_text.strip(),
    }

    storage.append_action(
        {
            "action": "log_feedback",
            "caller_id": caller_id,
            "role": role,
            "feedback": feedback,
            "timestamp": storage.get("meta")["now"],
        }
    )

    return {"feedback": feedback}
