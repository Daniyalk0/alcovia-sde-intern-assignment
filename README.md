# Alcovia Assistant Tool API

**SDE Intern Take-Home Assignment — AI Agents & Internal Systems**

Built by **Daniyal Khan**.

This project implements the backend tool layer for an AI assistant supporting students, parents, and coaches. It exposes structured HTTP endpoints for retrieving student information, answering FAQs, and performing actions.

My focus was to keep the implementation simple, privacy-conscious, and easy to extend, while ensuring that actions persist and access is controlled by caller relationships.

## Getting Started

**Requirements:** Python 3.10+

```bash
# Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the API
uvicorn app.main:app --reload
```

API documentation is available at `http://127.0.0.1:8000/docs`.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/tools` | Discover available tools and schemas |
| POST | `/tools/{tool_name}` | Execute a tool |
| POST | `/reset` | Restore original dataset and clear action logs |

### Available Tools

- `list_students`
- `get_roadmap`
- `list_sessions`
- `get_progress`
- `search_faqs`
- `reschedule_session`
- `escalate_to_coach`
- `log_feedback`

### Example Request

```json
{
  "caller_id": "P007",
  "role": "parent",
  "args": {
    "student_id": "ST008"
  }
}
```

Send this to `POST /tools/get_progress`.

Successful responses use:

```json
{
  "ok": true,
  "data": {}
}
```

Errors use:

```json
{
  "ok": false,
  "error": {
    "code": "forbidden",
    "message": "..."
  }
}
```

## Security & Implementation Notes

- Teens can access their own records, parents can access linked students, and coaches can access assigned students.
- Authorization is based on IDs and dataset relationships, not names.
- Internal session notes are never exposed in tool responses.
- Actions are recorded in `data/actions_log.jsonl`.
- Rescheduling updates the dataset so subsequent requests see the change.
- The dataset's `meta.json` timestamp is used as the reference time for scheduling.

The API uses the provided synthetic dataset. Caller identity and role are supplied in requests for this assignment; this is not a production authentication system.

## Testing

Run the test suite with:

```bash
python -m pytest -v
```
