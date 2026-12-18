import json
import shutil
from pathlib import Path
from typing import Any

from app.config import DATA_DIR, DATA_FILES, ACTION_LOG


class Storage:
    def __init__(self):
        self.data: dict[str, Any] = {}
        self.load_all()

    def load_all(self) -> None:
        """Load every dataset from disk."""
        for key, filename in DATA_FILES.items():
            path = DATA_DIR / filename

            with path.open("r", encoding="utf-8") as file:
                self.data[key] = json.load(file)

    def get(self, dataset: str) -> Any:
        """Return a loaded dataset."""
        if dataset not in self.data:
            raise KeyError(f"Unknown dataset: {dataset}")

        return self.data[dataset]

    def find(self, dataset: str, field: str, value: Any) -> dict | None:
        """Find a record by a field value."""
        records = self.get(dataset)

        return next((record for record in records if record.get(field) == value), None)

    def save(self, dataset: str) -> None:
        """Persist a modified dataset using an atomic file replacement."""
        if dataset not in DATA_FILES:
            raise KeyError(f"Unknown dataset: {dataset}")

        path = DATA_DIR / DATA_FILES[dataset]
        temp_path = path.with_suffix(".tmp")

        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(self.data[dataset], file, indent=2, ensure_ascii=False)

        temp_path.replace(path)

    def append_action(self, action: dict) -> None:
        """Append a successful action to the action log."""
        with ACTION_LOG.open("a", encoding="utf-8") as file:
            file.write(json.dumps(action, ensure_ascii=False) + "\n")

    def reset(self) -> None:
        """Restore original datasets and clear action history."""
        for key, filename in DATA_FILES.items():
            if key == "sample_calls":
                continue

            path = DATA_DIR / filename
            original = DATA_DIR / "original" / filename

            if original.exists():
                shutil.copy2(original, path)

        if ACTION_LOG.exists():
            ACTION_LOG.unlink()

        self.load_all()


storage = Storage()
