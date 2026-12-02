"""Offscreen end-to-end checks for the independent Hot 100 desktop window."""
from __future__ import annotations

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from datetime import date
import tempfile
import unittest
from pathlib import Path
from typing import cast
from unittest.mock import patch

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication, QComboBox, QDialog, QListWidget, QSpinBox

import app_window
from achievements import TROPHIES
from official_content import load_content
from storage import ProgressStore


class PracticeWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "state.json"
        self.guard = patch.object(app_window, "STATE_PATH", self.path)
        self.guard.start()
        self.window = app_window.Hot100Window()
        self.window.show()

    def tearDown(self) -> None:
        self.window.close()
        self.guard.stop()
        self.folder.cleanup()

    def test_statement_template_and_hint(self) -> None:
        self.assertEqual(self.window.today_list.count(), 0)
        self.assertFalse(self.window.store.state["plan_enabled"])
        self.assertEqual(self.window.problem_list.count(), 100)
        self.assertEqual(self.window.code.toPlainText(), load_content()["two-sum"].template)
        self.assertNotIn("本地判题接口", self.window.summary.toPlainText())
        self.window.hint_button.click()
        self.assertTrue(self.window.hint.isVisible())
        self.assertIn("哈希", self.window.hint.toPlainText())
        self.window.problem_list.setCurrentRow(46)
        self.assertNotIn("本地判题接口", self.window.summary.toPlainText())
        self.assertFalse(self.window.hint.isVisible())

    def test_three_column_layout_groups_and_widths(self) -> None:
        splitter = self.window.main_splitter
        self.assertEqual(splitter.orientation(), Qt.Orientation.Horizontal)
        self.assertEqual(splitter.count(), 3)
        self.assertIs(self.window.problem_list.parentWidget(), splitter.widget(0))
        self.assertIs(self.window.today_list.parentWidget(), splitter.widget(0))
        for widget in (self.window.summary, self.window.hint, self.window.done_button,
                       self.window.star_button, self.window.add_today_button,
                       self.window.pin_button, self.window.official_button):
            self.assertIs(widget.parentWidget(), splitter.widget(1))
        for widget in (self.window.notes, self.window.code, self.window.console,
                       self.window.run_button):
            self.assertIs(widget.parentWidget(), splitter.widget(2))
        self.app.processEvents()
        sidebar, problem, work = splitter.sizes()
        self.assertLess(sidebar, problem)
        self.assertLess(problem, work)
        splitter.setSizes([225, 440, 535])
        self.assertEqual(splitter.count(), 3)
        self.window.resize(1200, 640)
        self.app.processEvents()
        widths = splitter.sizes()
        self.assertGreaterEqual(widths[0], 220)
        self.assertGreaterEqual(widths[1], 420)
        self.assertGreaterEqual(widths[2], 440)

    def test_third_column_editor_judge_and_notes_survive_navigation(self) -> None:
        self.window.notes.setPlainText("复习哈希表")
        self.window.code.setPlainText(
            "class Solution:\n"
            "    def twoSum(self, nums, target):\n"
            "        seen = {}\n"
            "        for index, value in enumerate(nums):\n"
            "            if target - value in seen: return [seen[target - value], index]\n"
            "            seen[value] = index\n"
        )
        self.window.run_button.click()
        self.assertIn("2/2", self.window.run_status.text())
        self.window._toggle_theme()
        self.window.problem_list.setCurrentRow(1)
        self.window.problem_list.setCurrentRow(0)
        self.assertEqual(self.window.notes.toPlainText(), "复习哈希表")
        self.assertIn("seen[value] = index", self.window.code.toPlainText())

    def test_plan_configuration_manual_add_completion_and_code_persistence(self) -> None:
        def configure() -> None:
            dialog = self.app.activeModalWidget()
            self.assertIsInstance(dialog, QDialog)
            dialog.findChild(QSpinBox).setValue(2)
            for control, value in zip(dialog.findChildren(QComboBox), ("数组", "中等")):
                cast(QComboBox, control).setCurrentText(value)
            dialog.accept()

        QTimer.singleShot(0, configure)
        self.window._plan_settings()
        self.assertEqual(self.window.store.state["daily_goal"], 2)
        self.assertEqual(self.window.today_list.count(), 2)
        numbers = self.window.store.state["plan_numbers"]
        self.assertTrue(all("数组" in app_window.PROBLEMS[n - 1].tags for n in numbers))
        self.window.code.setPlainText("class Solution:\n    def twoSum(self, nums, target):\n        return [2, 3]")
        self.window.add_today_button.click()
        self.assertIn(1, self.window.store.state["plan_numbers"])
        self.window.done_button.click()
        self.assertIn("1/3", self.window.today_progress.text())
        self.assertIn("twoSum", ProgressStore(self.path).text("code", 1))

        def change_goal() -> None:
            dialog = self.app.activeModalWidget()
            dialog.findChild(QSpinBox).setValue(4)
            dialog.accept()

        QTimer.singleShot(0, change_goal)
        self.window._plan_settings()
        self.assertEqual(self.window.today_list.count(), 4)
        self.assertIn("1/4", self.window.today_progress.text())
        self.assertIn(1, self.window.store.state["plan_numbers"])

    def test_midnight_rollover_preserves_overflow_pins(self) -> None:
        class Tomorrow(date):
            @classmethod
            def today(cls) -> date:
                return date(2030, 1, 2)

        self.window.store.state["daily_goal"] = 2
        self.window.store.state["plan_enabled"] = True
        self.window.store.state["plan_date"] = "2030-01-01"
        self.window.store.state["plan_pinned"] = [1, 2, 3, 4]
        with patch.object(app_window, "date", Tomorrow):
            self.window._check_day()
        self.assertEqual(self.window.store.state["plan_date"], "2030-01-02")
        self.assertEqual(self.window.store.state["plan_numbers"], [1, 2])
        self.assertEqual(self.window.store.state["plan_pinned"], [3, 4])

    def test_empty_plan_stays_empty_on_rollover_until_configured(self) -> None:
        self.window.store.state["plan_date"] = "2000-01-01"
        self.window._check_day()
        self.assertEqual(self.window.today_list.count(), 0)
        self.assertEqual(self.window.store.state["plan_numbers"], [])

    def test_first_use_trophies_animate_once_and_persist(self) -> None:
        self.window.hint_button.click()
        self.assertIn("hint_first", self.window.store.state["achievements"])
        self.assertTrue(self.window.trophy_unlock.isVisible())
        self.assertEqual(self.window.trophy_unlock.title.text(), "铜奖杯 · 灵光一现")
        self.window.hint_button.click()
        self.window.hint_button.click()
        self.assertEqual(self.window.trophy_unlock._queue, [])
        self.window.notes.setPlainText("   ")
        self.assertNotIn("note_first", self.window.store.state["achievements"])
        self.window.notes.setPlainText("记录边界条件")
        self.assertIn("note_first", self.window.store.state["achievements"])
        self.window.add_today_button.click()
        self.assertIn("plan_first", self.window.store.state["achievements"])
        self.assertEqual(self.window.today_list.count(), 1)
        self.assertFalse(self.window.store.state["plan_enabled"])
        self.window.add_today_button.click()
        self.assertEqual(len(self.window.trophy_unlock._queue), 2)
        self.assertEqual(set(ProgressStore(self.path).state["achievements"]),
                         {"hint_first", "note_first", "plan_first"})
        self.assertEqual(len(TROPHIES), 24)

    def test_remove_selected_today_plan_without_touching_progress_or_ac(self) -> None:
        state = self.window.store.state
        state["plan_date"] = date.today().isoformat()
        state["plan_numbers"] = [1, 2]
        state["completed"] = [1]
        state["ac_numbers"] = [1]
        state["ac_dates"] = {"1": date.today().isoformat()}
        self.window._update_today()
        self.window.today_list.setCurrentRow(0)
        self.window.remove_today_button.click()
        self.assertEqual(state["plan_numbers"], [2])
        self.assertEqual(self.window.today_list.count(), 1)
        self.assertTrue(self.window.store.completed(1))
        self.assertEqual(state["ac_numbers"], [1])
        self.assertEqual(ProgressStore(self.path).state["plan_numbers"], [2])
        self.window.remove_today_button.click()  # No selected item: safe no-op.
        self.assertEqual(state["plan_numbers"], [2])

    def test_code_area_dominates_and_ac_wa_colors_persist_in_dark_mode(self) -> None:
        self.app.processEvents()
        self.assertGreater(self.window.code.height(), self.window.notes.height() * 2)
        self.assertGreater(self.window.code.height(), self.window.console.height() * 2)
        correct = ("class Solution:\n"
                   "    def twoSum(self, nums, target):\n"
                   "        seen = {}\n"
                   "        for i, value in enumerate(nums):\n"
                   "            if target - value in seen: return [seen[target - value], i]\n"
                   "            seen[value] = i")
        self.window.code.setPlainText(correct)
        self.window.run_button.click()
        self.assertTrue(self.window.run_status.text().startswith("AC"))
        self.assertIn("color: #15803d", self.window.run_status.styleSheet())
        self.assertEqual(self.window.run_status.palette().color(QPalette.ColorRole.WindowText).name(), "#15803d")
        self.assertEqual(self.window.store.state["ac_numbers"], [1])
        self.assertIn("ac1", self.window.store.state["achievements"])
        self.assertFalse(self.window.store.completed(1))  # AC differs from manual completion.
        self.window.notes.setPlainText("继续练习")
        self.assertTrue(self.window.run_status.text().startswith("AC"))
        self.window._toggle_theme()
        self.assertIn("color: #4ade80", self.window.run_status.styleSheet())
        self.window.code.setPlainText("def solve(nums, target):\n    return [2, 3]")
        self.assertIn("待重新测试", self.window.run_status.text())
        self.assertEqual(self.window.console.toPlainText(), "")
        self.window.run_button.click()
        self.assertTrue(self.window.run_status.text().startswith("WA"))
        self.assertIn("color: #f87171", self.window.run_status.styleSheet())
        self.assertEqual(self.window.run_status.palette().color(QPalette.ColorRole.WindowText).name(), "#f87171")
        self.assertIn("用例 2：WA", self.window.console.toPlainText())
        self.assertEqual(self.window.store.state["ac_numbers"], [1])
        self.window.code.setPlainText("not valid python(")
        self.window.run_button.click()
        self.assertTrue(self.window.run_status.text().startswith("WA"))
        self.window.problem_list.setCurrentRow(1)
        self.assertNotIn("WA", self.window.run_status.text())
        self.assertNotIn("color:", self.window.run_status.styleSheet())

    def test_real_ac_unlocks_first_daily_ak_and_shows_trophy_dialog(self) -> None:
        state = self.window.store.state
        state["plan_date"] = date.today().isoformat()
        state["plan_numbers"] = [1]
        self.window.code.setPlainText(
            "def solve(nums, target):\n"
            "    for i in range(len(nums)):\n"
            "        for j in range(i + 1, len(nums)):\n"
            "            if nums[i] + nums[j] == target: return [i, j]"
        )
        self.window.run_button.click()
        self.assertTrue({"ac1", "first_ak"} <= set(state["achievements"]))
        self.assertEqual(set(ProgressStore(self.path).state["achievements"]), set(state["achievements"]))

        def inspect_dialog() -> None:
            dialog = self.app.activeModalWidget()
            self.assertIsInstance(dialog, QDialog)
            cups = dialog.findChild(QListWidget)
            self.assertEqual(cups.count(), len(app_window.TROPHIES))
            self.assertTrue(all(not cups.item(index).icon().isNull() for index in range(cups.count())))
            self.assertTrue(any("已获得  金奖杯 · 首次每日 AK" in cups.item(index).text()
                                for index in range(cups.count())))
            self.assertTrue(any("未解锁  白金奖杯" in cups.item(index).text()
                                for index in range(cups.count())))
            dialog.accept()

        QTimer.singleShot(0, inspect_dialog)
        self.window.achievement_action.trigger()


if __name__ == "__main__":
    unittest.main()

