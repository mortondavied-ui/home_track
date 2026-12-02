"""Persistent JSON storage with exception handling for HomeTrack."""

import json
from pathlib import Path
from typing import List, Tuple

from models import HomeItem


def load_items(filepath: str) -> Tuple[List[HomeItem], str]:
    """Load HomeItem records from JSON. Returns (items_list, status_message)."""
    path = Path(filepath)
    if not path.exists():
        return [], f"No data file found at '{filepath}'. Starting with an empty inventory."

    try:
        content = path.read_text(encoding="utf-8")
        if not content.strip():
            return [], "Data file is empty. Starting with an empty inventory."
        raw_list = json.loads(content)
        if not isinstance(raw_list, list):
            raise ValueError("Expected a JSON array of item objects.")
        items = [HomeItem.from_dict(record) for record in raw_list]
        return items, f"Loaded {len(items)} item(s) from '{filepath}'."
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        return [], f"Warning: Could not load '{filepath}' ({exc}). Starting empty."


def save_items(filepath: str, items: List[HomeItem]) -> Tuple[bool, str]:
    """Save HomeItem objects to a UTF-8 JSON file."""
    path = Path(filepath)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = [item.to_dict() for item in items]
        path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return True, f"Saved {len(items)} item(s) to '{filepath}'."
    except OSError as exc:
        return False, f"Error saving to '{filepath}': {exc}"
