"""Read authorized offline question content and optional structured judge cases.

The user-owned JSON file is deliberately separate from application code and
progress data. All keys use catalog slugs rather than mutable list indices.
"""
from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from practice_cases import CASES, Case
from problems import PROBLEMS

CONTENT_PATH = Path(__file__).resolve().with_name("official_content.json")
SLUGS = frozenset(problem.slug for problem in PROBLEMS)
RETIRED = frozenset({"word-break-ii", "best-time-to-buy-and-sell-stock-ii",
                     "best-time-to-buy-and-sell-stock-iii", "merge-sorted-array",
                     "missing-number", "meeting-rooms-ii"})


@dataclass(frozen=True)
class LicensedQuestion:
    html: str
    examples: str = ""
    cases: tuple[Case, ...] = ()
    template: str = ""


def parse_content(data: Any) -> dict[str, LicensedQuestion]:
    """Validate an import completely before allowing it to replace defaults."""
    if not isinstance(data, dict) or not isinstance(data.get("problems"), dict):
        raise ValueError("题库文件需包含 problems 对象。")
    parsed: dict[str, LicensedQuestion] = {}
    for slug, item in data["problems"].items():
        if slug not in SLUGS:
            raise ValueError(f"题库中含未知 slug：{slug}")
        if not isinstance(item, dict) or not isinstance(item.get("html"), str) or not item["html"].strip():
            raise ValueError(f"{slug} 的 html 必须是非空字符串。")
        examples = item.get("examples", "")
        if not isinstance(examples, str):
            raise ValueError(f"{slug} 的 examples 必须是字符串。")
        template = item.get("template", "")
        if not isinstance(template, str):
            raise ValueError(f"{slug} 的 template 必须是字符串。")
        raw_cases = item.get("cases", [])
        if not isinstance(raw_cases, list):
            raise ValueError(f"{slug} 的 cases 必须是数组。")
        cases = []
        for index, entry in enumerate(raw_cases, start=1):
            if not isinstance(entry, dict) or not isinstance(entry.get("args"), list) or "expected" not in entry:
                raise ValueError(f"{slug} 的第 {index} 条用例需要 args 数组和 expected 字段。")
            note = entry.get("note", "授权用例")
            if not isinstance(note, str):
                raise ValueError(f"{slug} 的第 {index} 条用例 note 必须是字符串。")
            cases.append(Case(tuple(entry["args"]), entry["expected"], note))
        parsed[slug] = LicensedQuestion(item["html"], examples, tuple(cases), template)
    return parsed


def load_content(path: Path = CONTENT_PATH) -> dict[str, LicensedQuestion]:
    if not path.exists():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"无法读取授权题库文件：{error}") from error
    if isinstance(raw, dict) and isinstance(raw.get("problems"), dict):
        old = set(raw["problems"]) & RETIRED
        if old:
            backup = path.with_name(path.name + ".before_hot100_fix.bak")
            if not backup.exists():
                shutil.copy2(path, backup)
            for slug in old:
                del raw["problems"][slug]
            temporary = path.with_suffix(path.suffix + ".tmp")
            temporary.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
            temporary.replace(path)
    return parse_content(raw)


def cases_for(slug: str, content: dict[str, LicensedQuestion]) -> tuple[Case, ...]:
    """Add explicitly structured licensed cases after bundled local cases."""
    return CASES[slug] + (content[slug].cases if slug in content else ())



