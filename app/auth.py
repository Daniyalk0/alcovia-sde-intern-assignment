from app.storage import storage
from app.errors import ToolError

VALID_ROLES = {"teen", "parent", "coach"}


def get_authorized_students(caller_id: str, role: str) -> list[str]:
    """Return student IDs this authenticated caller can access."""

    if role not in VALID_ROLES:
        raise ToolError("forbidden", "Invalid caller role.")

    if role == "teen":
        student = storage.find("students", "student_id", caller_id)

        if not student:
            raise ToolError("forbidden", "Caller identity is not recognized.")

        return [student["student_id"]]

    if role == "parent":
        parent = storage.find("parents", "parent_id", caller_id)

        if not parent:
            raise ToolError("forbidden", "Caller identity is not recognized.")

        return parent.get("student_ids", [])

    if role == "coach":
        coach = storage.find("coaches", "coach_id", caller_id)

        if not coach:
            raise ToolError("forbidden", "Caller identity is not recognized.")

        return coach.get("student_ids", [])


def authorize_student(caller_id: str, role: str, student_id: str) -> dict:
    """Verify caller identity and access to a specific student."""

    allowed_students = get_authorized_students(caller_id, role)

    student = storage.find("students", "student_id", student_id)

    if not student:
        raise ToolError("not_found", "Student not found.")

    if student_id not in allowed_students:
        raise ToolError("forbidden", "You are not authorized to access this student.")

    return student
