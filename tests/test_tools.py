import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage
from app.config import ACTION_LOG

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_data():
    """Keep every test independent of previous changes."""
    storage.reset()
    yield
    storage.reset()


def test_all_eight_tools_are_discoverable():
    response = client.get("/tools")

    assert response.status_code == 200
    names = {tool["name"] for tool in response.json()["tools"]}

    assert names == {
        "list_students",
        "get_roadmap",
        "list_sessions",
        "get_progress",
        "search_faqs",
        "reschedule_session",
        "escalate_to_coach",
        "log_feedback",
    }


def test_parent_cannot_access_unrelated_student():
    response = client.post(
        "/tools/get_progress",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {"student_id": "ST001"},
        },
    )

    assert response.json()["ok"] is False
    assert response.json()["error"]["code"] == "forbidden"


def test_parent_only_sees_linked_students():
    response = client.post(
        "/tools/list_students",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {},
        },
    )

    assert response.json()["ok"] is True
    students = response.json()["data"]["students"]

    assert students
    assert all(s["student_id"] == "ST008" for s in students)


def test_session_response_never_exposes_internal_notes():
    response = client.post(
        "/tools/list_sessions",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {"student_id": "ST008"},
        },
    )

    assert response.json()["ok"] is True

    for session in response.json()["data"]["sessions"]:
        assert "internal_note" not in session


def test_missing_required_argument_returns_invalid_request():
    response = client.post(
        "/tools/get_progress",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {},
        },
    )

    assert response.json()["ok"] is False
    assert response.json()["error"]["code"] == "invalid_request"


def test_unknown_tool_returns_not_found():
    response = client.post(
        "/tools/unknown_tool",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {},
        },
    )

    assert response.json()["ok"] is False
    assert response.json()["error"]["code"] == "not_found"


def test_rescheduling_persists_and_logs_action():
    response = client.post(
        "/tools/reschedule_session",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {
                "session_id": "S044",
                "new_start": "2026-12-25T15:00:00+05:30",
            },
        },
    )

    assert response.json()["ok"] is True
    assert response.json()["data"]["session"]["start"] == ("2026-12-25T15:00:00+05:30")

    sessions_response = client.post(
        "/tools/list_sessions",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {"student_id": "ST008"},
        },
    )

    updated = next(
        s
        for s in sessions_response.json()["data"]["sessions"]
        if s["session_id"] == "S044"
    )
    assert updated["start"] == "2026-12-25T15:00:00+05:30"

    assert ACTION_LOG.exists()
    assert "reschedule_session" in ACTION_LOG.read_text(encoding="utf-8")


def test_escalation_is_logged():
    response = client.post(
        "/tools/escalate_to_coach",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {
                "student_id": "ST008",
                "reason": "Needs additional support",
            },
        },
    )

    assert response.json()["ok"] is True
    assert "task_id" in response.json()["data"]["task"]
    assert "escalate_to_coach" in ACTION_LOG.read_text(encoding="utf-8")


def test_feedback_is_logged():
    response = client.post(
        "/tools/log_feedback",
        json={
            "caller_id": "P007",
            "role": "parent",
            "args": {
                "student_id": "ST008",
                "feedback": "The sessions are helpful.",
            },
        },
    )

    assert response.json()["ok"] is True
    assert "feedback_id" in response.json()["data"]["feedback"]
    assert "log_feedback" in ACTION_LOG.read_text(encoding="utf-8")


def test_reset_restores_data_and_clears_action_log():
    storage.append_action({"action": "test_action"})

    response = client.post("/reset")

    assert response.json()["ok"] is True
    assert not ACTION_LOG.exists()


def test_invalid_role_returns_invalid_request():
    response = client.post(
        "/tools/list_students",
        json={
            "caller_id": "P007",
            "role": "admin",
            "args": {},
        },
    )

    assert response.json()["ok"] is False
    assert response.json()["error"]["code"] == "invalid_request"


def test_missing_caller_id_returns_invalid_request():
    response = client.post(
        "/tools/list_students",
        json={
            "role": "parent",
            "args": {},
        },
    )

    assert response.json()["ok"] is False
    assert response.json()["error"]["code"] == "invalid_request"
