"""JSON persistence for the standalone Hot 100 desktop app."""
from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path
from typing import Any

from achievements import TROPHY_KEYS

DEFAULT_STATE: dict[str, Any] = {
    "completed": [], "starred": [], "notes": {}, "code": {}, "stdin": {},
    "expected": {}, "theme": "light", "catalog_version": 2,
    "daily_goal": 3, "plan_category": "全部", "plan_difficulty": "全部", "plan_enabled": False,
    "plan_date": "", "plan_numbers": [], "plan_pinned": [], "completed_dates": {},
    "ac_numbers": [], "ac_dates": {}, "ac_days": [], "achievements": [],
}

REPLACED_NUMBERS = frozenset({78, 89, 90, 93, 97, 100})


def _fresh_state() -> dict[str, Any]:
    """Return independent defaults without turning scalar strings into lists."""
    return {key: value.copy() if isinstance(value, dict) else list(value) if isinstance(value, list) else value for key, value in DEFAULT_STATE.items()}


class ProgressStore:
    """Keep user progress local and tolerate missing or malformed state files."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.state = self._load()

    def _load(self) -> dict[str, Any]:
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return _fresh_state()
        if not isinstance(payload, dict):
            return _fresh_state()
        if payload.get("catalog_version") != 2:
            # Preserve every field of the original file before changing numeric IDs.
            backup = self.path.with_name(self.path.name + ".before_hot100_fix.bak")
            if not backup.exists():
                shutil.copy2(self.path, backup)
            for field in ("completed", "starred"):
                if isinstance(payload.get(field), list):
                    payload[field] = [n for n in payload[field] if n not in REPLACED_NUMBERS]
            for field in ("notes", "code", "stdin", "expected"):
                if isinstance(payload.get(field), dict):
                    for number in REPLACED_NUMBERS:
                        payload[field].pop(str(number), None)
            payload["catalog_version"] = 2
        defaults = _fresh_state()
        state = {key: payload.get(key, defaults[key]) for key in DEFAULT_STATE}
        for key in ("completed", "starred"):
            state[key] = [item for item in state[key] if isinstance(item, int)] if isinstance(state[key], list) else []
        for key in ("notes", "code", "stdin", "expected"):
            state[key] = {str(item): value for item, value in state[key].items() if isinstance(value, str)} if isinstance(state[key], dict) else {}
        state["theme"] = state["theme"] if state["theme"] in {"light", "dark"} else "light"
        state["daily_goal"] = state["daily_goal"] if type(state["daily_goal"]) is int and 1 <= state["daily_goal"] <= 20 else 3
        for key in ("plan_category", "plan_difficulty", "plan_date"):
            state[key] = state[key] if isinstance(state[key], str) else defaults[key]
        for key in ("plan_numbers", "plan_pinned"):
            state[key] = list(dict.fromkeys(number for number in state[key]
                              if type(number) is int and 1 <= number <= 100)) if isinstance(state[key], list) else []
        state["plan_enabled"] = (payload["plan_enabled"] if type(payload.get("plan_enabled")) is bool
                                 else bool(state["plan_numbers"] or state["plan_pinned"] or
                                           state["daily_goal"] != 3 or state["plan_category"] != "全部" or
                                           state["plan_difficulty"] != "全部"))
        state["completed_dates"] = {str(key): value for key, value in state["completed_dates"].items()
                                    if str(key).isdigit() and isinstance(value, str)} if isinstance(state["completed_dates"], dict) else {}
        state["ac_numbers"] = sorted({number for number in state["ac_numbers"]
                                     if type(number) is int and 1 <= number <= 100}) if isinstance(state["ac_numbers"], list) else []
        state["ac_dates"] = {str(key): value for key, value in state["ac_dates"].items()
                             if str(key).isdigit() and 1 <= int(key) <= 100 and _valid_day(value)} if isinstance(state["ac_dates"], dict) else {}
        state["ac_days"] = sorted({value for value in state["ac_days"]
                                   if _valid_day(value)}) if isinstance(state["ac_days"], list) else []
        state["achievements"] = list(dict.fromkeys(key for key in state["achievements"]
                                                    if isinstance(key, str) and key in TROPHY_KEYS)) if isinstance(state["achievements"], list) else []
        return state

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def completed(self, number: int) -> bool:
        return number in self.state["completed"]

    def starred(self, number: int) -> bool:
        return number in self.state["starred"]

    def theme(self) -> str:
        return self.state["theme"]

    def toggle_theme(self) -> str:
        self.state["theme"] = "dark" if self.theme() == "light" else "light"
        return self.theme()

    def toggle_completed(self, number: int) -> bool:
        values = self.state["completed"]
        if number in values:
            values.remove(number)
            return False
        values.append(number)
        values.sort()
        return True

    def toggle_starred(self, number: int) -> bool:
        values = self.state["starred"]
        if number in values:
            values.remove(number)
            return False
        values.append(number)
        values.sort()
        return True

    def text(self, kind: str, number: int) -> str:
        return self.state[kind].get(str(number), "")

    def set_text(self, kind: str, number: int, value: str) -> None:
        if kind not in {"notes", "code", "stdin", "expected"}:
            raise ValueError(f"Unsupported text kind: {kind}")
        self.state[kind][str(number)] = value


def _valid_day(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False





