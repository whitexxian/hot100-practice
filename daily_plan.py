"""Deterministic, locally persisted daily-practice scheduling."""
from __future__ import annotations

from datetime import date
import random

from problems import Problem


def choose_today(problems: tuple[Problem, ...], completed: set[int], *,
                 day: date, goal: int, category: str = "全部", difficulty: str = "全部",
                 pinned: tuple[int, ...] = ()) -> list[int]:
    """Choose unsolved pinned questions first, then repeatable day-specific picks."""
    available = {problem.number: problem for problem in problems if problem.number not in completed}
    chosen = [number for number in dict.fromkeys(pinned) if number in available][:goal]
    if len(chosen) == goal:
        return chosen
    filtered = [problem.number for problem in problems if problem.number in available
                and problem.number not in chosen
                and (category == "全部" or category in problem.tags)
                and (difficulty == "全部" or difficulty == problem.difficulty)]
    rng = random.Random(day.isoformat() + category + difficulty)
    rng.shuffle(filtered)
    chosen.extend(filtered[:goal - len(chosen)])
    return chosen


def progress_today(dates: dict[str, str], numbers: list[int], day: date) -> int:
    return sum(dates.get(str(number)) == day.isoformat() for number in numbers)


