TOOL_DEFINITIONS = [
    {
        "name": "list_students",
        "description": "List students the caller is authorized to access.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "get_roadmap",
        "description": "Get a student's learning roadmap.",
        "parameters": {
            "type": "object",
            "properties": {
                "student_id": {"type": "string"},
            },
            "required": ["student_id"],
        },
    },
    {
        "name": "list_sessions",
        "description": "List sessions for an authorized student.",
        "parameters": {
            "type": "object",
            "properties": {
                "student_id": {"type": "string"},
            },
            "required": ["student_id"],
        },
    },
    {
        "name": "get_progress",
        "description": "Get progress entries for an authorized student.",
        "parameters": {
            "type": "object",
            "properties": {
                "student_id": {"type": "string"},
            },
            "required": ["student_id"],
        },
    },
    {
        "name": "search_faqs",
        "description": "Search FAQs available to the caller's role.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "reschedule_session",
        "description": "Request a new time for an authorized session.",
        "parameters": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "new_start": {
                    "type": "string",
                    "description": "New start time in ISO 8601 format, including timezone.",
                },
            },
            "required": ["session_id", "new_start"],
        },
    },
    {
        "name": "escalate_to_coach",
        "description": "Create a task for the student's assigned coach.",
        "parameters": {
            "type": "object",
            "properties": {
                "student_id": {"type": "string"},
                "reason": {"type": "string"},
            },
            "required": ["student_id", "reason"],
        },
    },
    {
        "name": "log_feedback",
        "description": "Record feedback about a student's learning experience.",
        "parameters": {
            "type": "object",
            "properties": {
                "student_id": {"type": "string"},
                "feedback": {"type": "string"},
            },
            "required": ["student_id", "feedback"],
        },
    },
]
