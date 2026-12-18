from typing import Literal, Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.tool_definitions import TOOL_DEFINITIONS
from app.read_tools import (
    list_students,
    get_roadmap,
    list_sessions,
    get_progress,
)
from app.errors import ToolError
from app.storage import storage
from app.faq_tools import search_faqs
from app.action_tools import (
    reschedule_session,
    escalate_to_coach,
    log_feedback,
)

app = FastAPI(title="Alcovia Assistant Tool API")


class ToolRequest(BaseModel):
    caller_id: str = Field(min_length=1)
    role: Literal["teen", "parent", "coach"]
    args: dict[str, Any] = Field(default_factory=dict)


@app.exception_handler(ToolError)
async def handle_tool_error(request: Request, exc: ToolError):
    return JSONResponse(
        status_code=200,
        content={
            "ok": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
            },
        },
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request,
    exc: RequestValidationError,
):
    return JSONResponse(
        status_code=200,
        content={
            "ok": False,
            "error": {
                "code": "invalid_request",
                "message": "Request body is invalid.",
            },
        },
    )


@app.get("/")
def health_check():
    return {"ok": True, "message": "Alcovia Tool API is running."}


@app.get("/tools")
def list_tools():
    return {"tools": TOOL_DEFINITIONS}


@app.post("/reset")
def reset_data():
    storage.reset()
    return {"ok": True, "message": "Data reset successfully."}


@app.post("/tools/{tool_name}")
def execute_tool(tool_name: str, request: ToolRequest):
    caller_id = request.caller_id
    role = request.role
    args = request.args

    handlers = {
        "list_students": lambda: list_students(caller_id, role),
        "get_roadmap": lambda: get_roadmap(caller_id, role, args),
        "list_sessions": lambda: list_sessions(caller_id, role, args),
        "get_progress": lambda: get_progress(caller_id, role, args),
        "search_faqs": lambda: search_faqs(caller_id, role, args),
        "reschedule_session": lambda: reschedule_session(caller_id, role, args),
        "escalate_to_coach": lambda: escalate_to_coach(caller_id, role, args),
        "log_feedback": lambda: log_feedback(caller_id, role, args),
    }

    handler = handlers.get(tool_name)

    if not handler:
        raise ToolError("not_found", f"Unknown tool: {tool_name}")

    return {"ok": True, "data": handler()}
