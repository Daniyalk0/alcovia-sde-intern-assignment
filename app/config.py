from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Original dataset directory
DATA_DIR = BASE_DIR / "data"

# Runtime action log
ACTION_LOG = DATA_DIR / "actions_log.jsonl"

# Dataset files
DATA_FILES = {
    "students": "students.json",
    "parents": "parents.json",
    "coaches": "coaches.json",
    "roadmaps": "roadmaps.json",
    "sessions": "sessions.json",
    "progress_logs": "progress_logs.json",
    "faqs": "faqs.json",
    "meta": "meta.json",
    "sample_calls": "sample_calls.json",
}
