  # Local-first achievement rules based on real all-case AC verdicts.
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from problems import PROBLEMS


@dataclass(frozen=True)
class Trophy:
    key: str
    tier: str
    title: str
    requirement: str


TROPHIES = (
    Trophy("ac1", "铜奖杯", "迈出第一步", "1 道不同题目获得 AC"),
    Trophy("plan_first", "铜奖杯", "今日启程", "首次手动将题目加入今日计划"),
    Trophy("ac5", "铜奖杯", "初露锋芒", "5 道不同题目获得 AC"),
    Trophy("hint_first", "铜奖杯", "灵光一现", "首次打开一道题的提示"),
    Trophy("note_first", "铜奖杯", "落笔有痕", "首次写下非空思路或笔记"),
    Trophy("ac20", "铜奖杯", "刷题达人", "20 道不同题目获得 AC"),
    Trophy("easy_first", "铜奖杯", "轻松开场", "首次 AC 一道简单题"),
    Trophy("medium_first", "铜奖杯", "进阶起步", "首次 AC 一道中等题"),
    Trophy("streak5", "铜奖杯", "五天连击", "连续 5 天各至少一次 AC"),
    Trophy("weekend", "铜奖杯", "周末也开工", "在周六或周日获得一次 AC"),
    Trophy("double_day", "铜奖杯", "再来一题", "同一天让 2 道不同题目获得 AC"),
    Trophy("repeat_day", "铜奖杯", "温故知新", "同一道题在不同日期再次获得 AC"),
    Trophy("easy_all", "银奖杯", "基础全通", "AC 热题 100 中全部简单题"),
    Trophy("hard_first", "银奖杯", "迎难而上", "首次 AC 一道困难题"),
    Trophy("ac50", "银奖杯", "半百挑战", "50 道不同题目获得 AC"),
    Trophy("streak7", "银奖杯", "一周坚持", "连续 7 天各至少一次 AC"),
    Trophy("streak14", "银奖杯", "双周达人", "连续 14 天各至少一次 AC"),
    Trophy("daily5", "银奖杯", "五连 AC", "同一天让 5 道不同题目获得 AC"),
    Trophy("medium_all", "金奖杯", "进阶全通", "AC 热题 100 中全部中等题"),
    Trophy("hard_all", "金奖杯", "难题征服者", "AC 热题 100 中全部困难题"),
    Trophy("ac75", "金奖杯", "冲刺百题", "75 道不同题目获得 AC"),
    Trophy("first_ak", "金奖杯", "首次每日 AK", "同一天将当天计划中的所有题目判为 AC"),
    Trophy("streak30", "金奖杯", "月度坚持", "连续 30 天各至少一次 AC"),
    Trophy("ac100", "白金奖杯", "百题全通", "100 道不同题目获得 AC，并集齐所有其他奖杯"),
)
TROPHY_KEYS = frozenset(trophy.key for trophy in TROPHIES)
DIFFICULTY_NUMBERS = {
    level: frozenset(problem.number for problem in PROBLEMS if problem.difficulty == level)
    for level in ("简单", "中等", "困难")
}
EVENT_KEYS = frozenset({"plan_first", "hint_first", "note_first"})


def streaks(days: list[str], today: date) -> tuple[int, int]:
    """Return active streak as of today/yesterday and historic longest streak."""
    valid = sorted({date.fromisoformat(value) for value in days if _is_date(value) and value <= today.isoformat()})
    if not valid:
        return 0, 0
    longest = current_run = 1
    last_run = 1
    for previous, following in zip(valid, valid[1:]):
        last_run = last_run + 1 if following - previous == timedelta(days=1) else 1
        longest = max(longest, last_run)
    if valid[-1] >= today - timedelta(days=1):
        current_run = last_run
    else:
        current_run = 0
    return current_run, longest


def _is_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
        return True
    except (TypeError, ValueError):
        return False


def _unlock(state: dict[str, Any], keys: set[str]) -> list[Trophy]:
    earned = set(state["achievements"])
    unlocked = []
    for trophy in TROPHIES:
        if trophy.key in keys and trophy.key not in earned:
            earned.add(trophy.key)
            unlocked.append(trophy)
    if len(state["ac_numbers"]) == len(PROBLEMS) and all(
        trophy.key in earned for trophy in TROPHIES if trophy.key != "ac100"
    ) and "ac100" not in earned:
        earned.add("ac100")
        unlocked.append(TROPHIES[-1])
    state["achievements"] = [trophy.key for trophy in TROPHIES if trophy.key in earned]
    return unlocked


def record_event(state: dict[str, Any], event: str) -> list[Trophy]:
    """Record a real first-use UI action, without inventing historic actions."""
    if event not in EVENT_KEYS:
        raise ValueError(f"Unknown trophy event: {event}")
    return _unlock(state, {event})


def record_ac(state: dict[str, Any], number: int, today: date) -> list[Trophy]:
    """Persist an AC event; return only trophies unlocked by this event."""
    if type(number) is not int or not 1 <= number <= 100:
        raise ValueError("题号必须在 1 到 100 之间")
    stamp = today.isoformat()
    repeated = (previous := state["ac_dates"].get(str(number))) is not None and previous != stamp
    if number not in state["ac_numbers"]:
        state["ac_numbers"].append(number)
        state["ac_numbers"].sort()
    state["ac_dates"][str(number)] = stamp
    if stamp not in state["ac_days"]:
        state["ac_days"].append(stamp)
        state["ac_days"].sort()
    _, longest = streaks(state["ac_days"], today)
    plan = state["plan_numbers"] if state["plan_date"] == stamp else []
    ak = bool(plan) and all(state["ac_dates"].get(str(item)) == stamp for item in plan)
    today_count = sum(day == stamp for day in state["ac_dates"].values())
    ac_numbers = set(state["ac_numbers"])
    qualified = set()
    for trophy in TROPHIES:
        if trophy.key in {"easy_first", "medium_first", "hard_first"}:
            level = {"easy_first": "简单", "medium_first": "中等", "hard_first": "困难"}[trophy.key]
            qualifies = bool(ac_numbers & DIFFICULTY_NUMBERS[level])
        elif trophy.key in {"easy_all", "medium_all", "hard_all"}:
            level = {"easy_all": "简单", "medium_all": "中等", "hard_all": "困难"}[trophy.key]
            qualifies = DIFFICULTY_NUMBERS[level] <= ac_numbers
        elif trophy.key.startswith("ac") and trophy.key != "ac100":
            qualifies = len(ac_numbers) >= int(trophy.key[2:])
        elif trophy.key.startswith("streak"):
            qualifies = longest >= int(trophy.key[6:])
        elif trophy.key == "first_ak":
            qualifies = ak
        elif trophy.key == "weekend":
            qualifies = today.weekday() >= 5
        elif trophy.key == "double_day":
            qualifies = today_count >= 2
        elif trophy.key == "daily5":
            qualifies = today_count >= 5
        elif trophy.key == "repeat_day":
            qualifies = repeated
        else:
            qualifies = False
        if qualifies:
            qualified.add(trophy.key)
    return _unlock(state, qualified)






