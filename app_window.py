"""Main window for the standalone local Hot 100 practice application."""
from __future__ import annotations

import os
import random
import sys
from datetime import date
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QFont, QKeySequence
from PySide6.QtWidgets import (
    QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QPlainTextEdit, QPushButton, QSpinBox, QSplitter, QTextBrowser,
    QTextEdit, QToolBar, QVBoxLayout, QWidget,
)

from code_editor import CodeEditor
from achievements import TROPHIES, record_ac, record_event, streaks
from daily_plan import choose_today, progress_today
from hints import hint_for
from official_content import CONTENT_PATH, cases_for, load_content
from problems import PROBLEMS, Problem
from runner import judge, official_entry_method
from storage import ProgressStore
from study_guide import description, format_value
from trophy_icons import trophy_icon
from trophy_unlock import TrophyUnlock

APP_DIR = Path(__file__).resolve().parent


def _progress_path() -> Path:
    if not getattr(sys, "frozen", False):
        return APP_DIR / "hot100_progress.json"
    portable = Path(sys.executable).resolve().parent / "hot100_progress.json"
    if portable.exists():
        return portable
    local_data = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    return local_data / "Hot100Practice" / "hot100_progress.json"


STATE_PATH = _progress_path()
DIFFICULTIES = ("全部难度", "简单", "中等", "困难")
STATUS_OPTIONS = ("全部状态", "未完成", "已完成", "已收藏")


class Hot100Window(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.store = ProgressStore(STATE_PATH)
        self.current: Problem | None = None
        self._loading = False
        self._last_verdict: bool | None = None
        self.setWindowTitle("")
        self.resize(1600, 900)
        self.setMinimumSize(1200, 640)
        self._build_ui()
        self.trophy_unlock = TrophyUnlock(self)
        self._reload_content()
        self._apply_theme()
        self._refresh_list()
        self.day_timer = QTimer(self)
        self.day_timer.timeout.connect(self._check_day)
        self.day_timer.start(60000)

    def _build_ui(self) -> None:
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        self.search = QLineEdit(placeholderText="搜索题号、中文名、英文名或标签")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._refresh_list)
        toolbar.addWidget(self.search)
        toolbar.addSeparator()
        self.difficulty = QComboBox()
        self.difficulty.addItems(DIFFICULTIES)
        self.difficulty.currentTextChanged.connect(self._refresh_list)
        toolbar.addWidget(self.difficulty)
        self.status = QComboBox()
        self.status.addItems(STATUS_OPTIONS)
        self.status.currentTextChanged.connect(self._refresh_list)
        toolbar.addWidget(self.status)
        toolbar.addSeparator()
        toolbar.addAction(self._action("随机一题", self._pick_random))
        toolbar.addAction(self._action("保存", self._save_current))
        toolbar.addAction(self._action("刷新题干", self._reload_content))
        toolbar.addAction(self._action("每日计划", self._plan_settings))
        self.achievement_action = self._action("奖杯", self._show_achievements)
        self.achievement_action.setIcon(trophy_icon("金奖杯"))
        toolbar.addAction(self.achievement_action)
        self.theme_action = self._action("", self._toggle_theme)
        toolbar.addAction(self.theme_action)

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(12, 8, 12, 12)
        self.progress = QLabel()
        self.progress.setObjectName("progress")
        layout.addWidget(self.progress)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter = splitter
        splitter.setChildrenCollapsible(False)
        self.problem_list = QListWidget()
        self.problem_list.setMinimumWidth(210)
        self.problem_list.currentItemChanged.connect(self._select_problem)
        sidebar = QWidget()
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(0, 0, 0, 0)
        side_layout.addWidget(self.problem_list, 3)
        side_layout.addWidget(QLabel("今日计划"))
        self.today_list = QListWidget()
        self.today_list.itemClicked.connect(self._open_planned)
        side_layout.addWidget(self.today_list, 1)
        self.remove_today_button = QPushButton("移除选中的计划题目")
        self.remove_today_button.setObjectName("secondary")
        self.remove_today_button.clicked.connect(self._remove_today_selected)
        side_layout.addWidget(self.remove_today_button)
        self.today_progress = QLabel()
        side_layout.addWidget(self.today_progress)
        sidebar.setMinimumWidth(220)
        splitter.addWidget(sidebar)
        problem_panel = self._make_problem_detail()
        problem_panel.setMinimumWidth(420)
        splitter.addWidget(problem_panel)
        work_panel = self._make_workspace()
        work_panel.setMinimumWidth(440)
        splitter.addWidget(work_panel)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 2)
        splitter.setSizes([260, 520, 820])
        layout.addWidget(splitter, 1)
        self.setCentralWidget(root)

    @staticmethod
    def _action(text: str, handler) -> QAction:
        action = QAction(text)
        action.triggered.connect(handler)
        return action

    def _make_problem_detail(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        self.title = QLabel("从左侧选择一道题")
        self.title.setObjectName("title")
        self.title.setWordWrap(True)
        self.meta = QLabel()
        self.meta.setObjectName("meta")
        self.summary = QTextBrowser()
        self.summary.setObjectName("summary")
        self.summary.setOpenExternalLinks(False)
        self.summary.document().setBaseUrl(QUrl.fromLocalFile(str(CONTENT_PATH.parent) + "/"))
        layout.addWidget(self.title)
        layout.addWidget(self.meta)
        layout.addWidget(self.summary, 3)
        self.hint_button = QPushButton("显示提示")
        self.hint_button.setObjectName("secondary")
        self.hint_button.clicked.connect(self._toggle_hint)
        layout.addWidget(self.hint_button)
        self.hint = QPlainTextEdit(readOnly=True)
        self.hint.setFont(QFont("Consolas", 10))
        self.hint.setVisible(False)
        layout.addWidget(self.hint, 2)
        actions = QHBoxLayout()
        self.done_button = QPushButton("标记完成")
        self.done_button.clicked.connect(self._toggle_done)
        self.star_button = QPushButton("☆ 收藏")
        self.star_button.setObjectName("secondary")
        self.star_button.clicked.connect(self._toggle_star)
        self.official_button = QPushButton("打开 LeetCode 官方题目 ↗")
        self.official_button.setObjectName("secondary")
        self.official_button.clicked.connect(self._open_official)
        self.add_today_button = QPushButton("加入今日计划")
        self.add_today_button.setObjectName("secondary")
        self.add_today_button.clicked.connect(self._add_current_today)
        self.pin_button = QPushButton("加入明日计划")
        self.pin_button.setObjectName("secondary")
        self.pin_button.clicked.connect(self._pin_current)
        for button in (self.done_button, self.star_button, self.add_today_button):
            actions.addWidget(button)
        layout.addLayout(actions)
        more_actions = QHBoxLayout()
        for button in (self.pin_button, self.official_button):
            more_actions.addWidget(button)
        layout.addLayout(more_actions)
        return panel

    def _make_workspace(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.addWidget(QLabel("我的思路 / 笔记"))
        self.notes = QTextEdit(placeholderText="记录关键思路、边界条件与复盘结论……")
        self.notes.textChanged.connect(self._on_text_changed)
        layout.addWidget(self.notes, 1)
        layout.addWidget(QLabel("Python 代码"))
        self.code = CodeEditor()
        self.code.setFont(QFont("Consolas", 11))
        self.code.textChanged.connect(self._on_text_changed)
        layout.addWidget(self.code, 6)
        runner_title = QLabel("测试结果")
        runner_title.setObjectName("runnerTitle")
        layout.addWidget(runner_title)
        run_row = QHBoxLayout()
        self.run_button = QPushButton("▶ 运行并判定")
        self.run_button.clicked.connect(self._run_current_code)
        self.run_status = QLabel("运行内置用例")
        self.run_status.setObjectName("runStatus")
        run_row.addWidget(self.run_button)
        run_row.addWidget(self.run_status, 1)
        layout.addLayout(run_row)
        self.console = QPlainTextEdit(readOnly=True, placeholderText="用例结果和错误信息将显示在这里。")
        self.console.setFont(QFont("Consolas", 10))
        self.console.setMaximumBlockCount(5000)
        layout.addWidget(self.console, 1)
        return panel

    def _apply_theme(self) -> None:
        dark = self.store.theme() == "dark"
        if dark:
            palette = {"bg": "#101418", "panel": "#171d24", "field": "#0d1117", "border": "#303b48", "text": "#e5e7eb", "muted": "#aab5c3", "select": "#1e3a5f", "secondary": "#283543", "line": "#17212d"}
        else:
            palette = {"bg": "#f6f8fb", "panel": "#ffffff", "field": "#ffffff", "border": "#dce3ed", "text": "#0f172a", "muted": "#475569", "select": "#dbeafe", "secondary": "#e8edf5", "line": "#f1f5f9"}
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{ background: {palette['bg']}; color: {palette['text']}; }}
            QToolBar {{ padding: 7px; spacing: 7px; background: {palette['panel']}; border-bottom: 1px solid {palette['border']}; }}
            QLineEdit, QComboBox, QTextEdit, QTextBrowser, QPlainTextEdit, QListWidget {{ background: {palette['field']}; color: {palette['text']}; border: 1px solid {palette['border']}; border-radius: 6px; padding: 6px; selection-background-color: {palette['select']}; }}
            QLineEdit {{ min-width: 300px; }} QListWidget::item {{ padding: 8px; border-radius: 4px; }} QListWidget::item:selected {{ background: {palette['select']}; color: {palette['text']}; }}
            QPushButton {{ background: #2563eb; color: white; border: none; border-radius: 6px; padding: 7px 12px; font-weight: 600; }} QPushButton:hover {{ background: #1d4ed8; }} QPushButton#secondary {{ background: {palette['secondary']}; color: {palette['text']}; }}
            QLabel#title {{ font-size: 21px; font-weight: 700; color: {palette['text']}; }} QLabel#meta, QLabel#progress, QLabel#runStatus {{ color: {palette['muted']}; }} QLabel#summary {{ color: {palette['text']}; font-size: 14px; }}
            QSplitter::handle {{ background: {palette['border']}; }}
        """)
        self.code.set_gutter_colors(palette["secondary"], palette["muted"], palette["line"])
        self.theme_action.setText("☀ 白色模式" if dark else "☾ 黑色模式")
        if self._last_verdict is not None:
            self._color_verdict(self._last_verdict)

    def _color_verdict(self, passed: bool) -> None:
        self._last_verdict = passed
        color = ("#4ade80" if self.store.theme() == "dark" else "#15803d") if passed else ("#f87171" if self.store.theme() == "dark" else "#b91c1c")
        self.run_status.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 17px;")

    def _toggle_theme(self) -> None:
        self.store.toggle_theme()
        self._apply_theme()
        if self.current:
            self._display_description(self.current)
        self._save_current()

    def _reload_content(self) -> None:
        try:
            self.official = load_content()
        except ValueError as error:
            self.official = {}
            self.statusBar().showMessage(str(error), 10000)
        if self.current:
            self._display_description(self.current)
            self._last_verdict = None
            self.run_status.setStyleSheet("")
            self.run_status.setText(f"已载入 {len(cases_for(self.current.slug, self.official))} 个用例")
        if hasattr(self, "progress"):
            self._update_progress()

    def _display_description(self, problem: Problem) -> None:
        question = self.official.get(problem.slug)
        if question is None:
            self.summary.setPlainText(description(problem).split("\n本地判题接口\n", 1)[0])
            return
        color = "#e5e7eb" if self.store.theme() == "dark" else "#0f172a"
        html = f'<div style="color:{color};font-size:14px">{question.html}</div>'
        self.summary.setHtml(html)

    def _matches(self, problem: Problem) -> bool:
        query = self.search.text().strip().lower()
        searchable = " ".join((str(problem.number), problem.title, problem.title_en, *problem.tags)).lower()
        if query and query not in searchable:
            return False
        difficulty = self.difficulty.currentText()
        if difficulty != "全部难度" and problem.difficulty != difficulty:
            return False
        status = self.status.currentText()
        if status == "已完成" and not self.store.completed(problem.number):
            return False
        if status == "未完成" and self.store.completed(problem.number):
            return False
        return status != "已收藏" or self.store.starred(problem.number)

    def _refresh_list(self) -> None:
        selected = self.current.number if self.current else None
        self.problem_list.blockSignals(True)
        self.problem_list.clear()
        for problem in filter(self._matches, PROBLEMS):
            marks = ("✓ " if self.store.completed(problem.number) else "") + ("★ " if self.store.starred(problem.number) else "")
            item = QListWidgetItem(f"{marks}{problem.number:>3}. {problem.title}")
            item.setData(Qt.ItemDataRole.UserRole, problem.number)
            item.setToolTip(f"{problem.title_en}\n{' · '.join(problem.tags)}")
            self.problem_list.addItem(item)
            if problem.number == selected:
                self.problem_list.setCurrentItem(item)
        self.problem_list.blockSignals(False)
        if self.problem_list.count() and self.problem_list.currentItem() is None:
            self.problem_list.setCurrentRow(0)
        self._update_progress()
        self._update_today()

    def _update_progress(self) -> None:
        done = sum(self.store.completed(problem.number) for problem in PROBLEMS)
        starred = sum(self.store.starred(problem.number) for problem in PROBLEMS)
        trophies = len(self.store.state["achievements"])
        self.achievement_action.setText(f"奖杯 {trophies}/{len(TROPHIES)}")
        self.progress.setText(f"学习进度：{done} / {len(PROBLEMS)} 已完成   ·   {starred} 已收藏   ·   {trophies} 座奖杯   ·   {len(self.official)} 道官方题干已缓存")

    def _show_achievements(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("成就奖杯")
        dialog.resize(580, 620)
        layout = QVBoxLayout(dialog)
        active, best = streaks(self.store.state["ac_days"], date.today())
        layout.addWidget(QLabel(f"AC 题目：{len(self.store.state['ac_numbers'])}/100   ·   当前连续：{active} 天   ·   最长连续：{best} 天"))
        earned = set(self.store.state["achievements"])
        layout.addWidget(QLabel(f"已获得 {len(earned)}/{len(TROPHIES)} 座奖杯 · 集齐其余奖杯解锁白金"))
        display = QListWidget()
        display.setIconSize(QSize(48, 48))
        for trophy in TROPHIES:
            unlocked = trophy.key in earned
            item = QListWidgetItem(f"{'已获得' if unlocked else '未解锁'}  {trophy.tier} · {trophy.title}\n{trophy.requirement}")
            item.setIcon(trophy_icon(trophy.tier, unlocked))
            item.setSizeHint(QSize(480, 65))
            display.addItem(item)
        layout.addWidget(display)
        close = QPushButton("关闭")
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec()

    def _announce_trophies(self, unlocked) -> None:
        if unlocked:
            self.store.save()
            self._update_progress()
            self.statusBar().showMessage("解锁奖杯：" + "、".join(trophy.title for trophy in unlocked), 8000)
            self.trophy_unlock.enqueue(unlocked)

    def _ensure_plan(self) -> None:
        today = date.today().isoformat()
        if self.store.state["plan_date"] != today:
            state = self.store.state
            state["plan_date"] = today
            state["plan_numbers"] = choose_today(
                PROBLEMS, set(state["completed"]), day=date.today(),
                goal=state["daily_goal"], category=state["plan_category"],
                difficulty=state["plan_difficulty"], pinned=tuple(state["plan_pinned"]),
            ) if state["plan_enabled"] else []
            state["plan_pinned"] = [number for number in state["plan_pinned"]
                                    if number not in state["plan_numbers"] and number not in state["completed"]]
            self.store.save()

    def _update_today(self) -> None:
        self._ensure_plan()
        numbers = self.store.state["plan_numbers"]
        self.today_list.clear()
        for number in numbers:
            problem = PROBLEMS[number - 1]
            prefix = "✓ " if self.store.completed(number) else "○ "
            item = QListWidgetItem(f"{prefix}{number}. {problem.title}")
            item.setData(Qt.ItemDataRole.UserRole, number)
            self.today_list.addItem(item)
        done = progress_today(self.store.state["completed_dates"], numbers, date.today())
        self.today_progress.setText(f"今天：{done}/{len(numbers)} 已完成 · 每日目标 {self.store.state['daily_goal']} 题")

    def _check_day(self) -> None:
        if self.store.state["plan_date"] != date.today().isoformat():
            self._update_today()

    def _open_planned(self, item: QListWidgetItem) -> None:
        number = item.data(Qt.ItemDataRole.UserRole)
        self.search.clear()
        self.difficulty.setCurrentIndex(0)
        self.status.setCurrentIndex(0)
        for row in range(self.problem_list.count()):
            if self.problem_list.item(row).data(Qt.ItemDataRole.UserRole) == number:
                self.problem_list.setCurrentRow(row)
                break

    def _remove_today_selected(self) -> None:
        selected = self.today_list.currentItem()
        if selected is None:
            self.statusBar().showMessage("先在今日计划中选中一道题，再点击移除", 3500)
            return
        number = selected.data(Qt.ItemDataRole.UserRole)
        if number not in self.store.state["plan_numbers"]:
            return
        self.store.state["plan_numbers"].remove(number)
        self.store.save()
        self._update_today()
        self.statusBar().showMessage("已从今日计划移除；题目进度与 AC 记录不受影响", 3500)

    def _plan_settings(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("每日计划")
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        goal = QSpinBox()
        goal.setRange(1, 20)
        goal.setValue(self.store.state["daily_goal"])
        category = QComboBox()
        categories = sorted({tag for problem in PROBLEMS for tag in problem.tags})
        category.addItems(["全部"] + categories)
        category.setCurrentText(self.store.state["plan_category"])
        difficulty = QComboBox()
        difficulty.addItems(["全部", "简单", "中等", "困难"])
        difficulty.setCurrentText(self.store.state["plan_difficulty"])
        form.addRow("每天练习题数", goal)
        form.addRow("优先专题", category)
        form.addRow("优先难度", difficulty)
        layout.addLayout(form)
        layout.addWidget(QLabel("确认后重新生成今天的计划。已完成题目不会重新安排。"))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            state = self.store.state
            today = date.today()
            finished = ([number for number in state["plan_numbers"]
                         if state["completed_dates"].get(str(number)) == today.isoformat()
                         and self.store.completed(number)]
                        if state["plan_date"] == today.isoformat() else [])
            state["daily_goal"] = goal.value()
            state["plan_category"] = category.currentText()
            state["plan_difficulty"] = difficulty.currentText()
            state["plan_enabled"] = True
            pending = choose_today(
                PROBLEMS, set(state["completed"]), day=today,
                goal=max(0, goal.value() - len(finished)),
                category=state["plan_category"], difficulty=state["plan_difficulty"],
                pinned=tuple(state["plan_pinned"]),
            )
            state["plan_date"] = today.isoformat()
            state["plan_numbers"] = finished + pending
            state["plan_pinned"] = [number for number in state["plan_pinned"]
                                    if number not in pending and not self.store.completed(number)]
            self.store.save()
            self._update_today()

    def _pin_current(self) -> None:
        if self.current is None:
            return
        number = self.current.number
        if number not in self.store.state["plan_pinned"]:
            self.store.state["plan_pinned"].append(number)
            self.store.state["plan_enabled"] = True
            self.store.save()
        self.statusBar().showMessage("已加入明日优先练习队列", 3500)

    def _add_current_today(self) -> None:
        if self.current is None:
            return
        if self.store.completed(self.current.number):
            self.statusBar().showMessage("这道题已完成，可取消完成后重新加入今日计划", 4000)
            return
        self._ensure_plan()
        number = self.current.number
        if number not in self.store.state["plan_numbers"]:
            self.store.state["plan_numbers"].append(number)
            self.store.save()
            self._announce_trophies(record_event(self.store.state, "plan_first"))
        self._update_today()

    def _toggle_hint(self) -> None:
        visible = not self.hint.isVisible()
        self.hint.setVisible(visible)
        self.hint_button.setText("收起提示" if visible else "显示提示")
        if visible and self.current:
            self._announce_trophies(record_event(self.store.state, "hint_first"))

    def _select_problem(self, item: QListWidgetItem | None, _previous: QListWidgetItem | None) -> None:
        if item is None:
            return
        self._save_current()
        self.current = PROBLEMS[item.data(Qt.ItemDataRole.UserRole) - 1]
        self._loading = True
        problem = self.current
        self.title.setText(f"{problem.number}. {problem.title}  ·  {problem.title_en}")
        self.meta.setText(f"{problem.difficulty}   |   {'  ·  '.join(problem.tags)}")
        self._display_description(problem)
        self.hint.setPlainText(hint_for(problem))
        self.hint.setVisible(False)
        self.hint_button.setText("显示提示")
        self.notes.setPlainText(self.store.text("notes", problem.number))
        self.code.setPlainText(self.store.text("code", problem.number) or
                               (self.official[problem.slug].template if problem.slug in self.official else "") or
                               problem.starter_code)
        self.console.clear()
        self._last_verdict = None
        self.run_status.setStyleSheet("")
        self.run_status.setText(f"已载入 {len(cases_for(problem.slug, self.official))} 个用例")
        self._loading = False
        self._update_problem_actions()

    def _update_problem_actions(self) -> None:
        if self.current:
            self.done_button.setText("取消完成" if self.store.completed(self.current.number) else "标记完成")
            self.star_button.setText("★ 已收藏" if self.store.starred(self.current.number) else "☆ 收藏")

    def _on_text_changed(self) -> None:
        if not self._loading:
            if self.sender() is self.code and self._last_verdict is not None:
                self._last_verdict = None
                self.run_status.setStyleSheet("")
                self.run_status.setText("代码已修改 · 待重新测试")
                self.console.clear()
            self._save_current()
            if self.sender() is self.notes and self.current and self.notes.toPlainText().strip():
                self._announce_trophies(record_event(self.store.state, "note_first"))

    def _save_current(self) -> None:
        if self.current is None or self._loading:
            return
        number = self.current.number
        self.store.set_text("notes", number, self.notes.toPlainText())
        self.store.set_text("code", number, self.code.toPlainText())
        try:
            self.store.save()
            self.statusBar().showMessage("已保存到本地", 1200)
        except OSError as error:
            QMessageBox.warning(self, "保存失败", f"无法写入本地进度文件：\n{error}")

    def _run_current_code(self) -> None:
        if self.current is None:
            return
        self._save_current()
        self._ensure_plan()
        cases = cases_for(self.current.slug, self.official)
        imported = self.official[self.current.slug].cases if self.current.slug in self.official else ()
        template = self.official[self.current.slug].template if self.current.slug in self.official else ""
        result = judge(self.code.toPlainText(), self.current.slug, extra_cases=imported,
                       entry_method=official_entry_method(template))
        if result.error:
            self.console.setPlainText(result.error)
            self._color_verdict(False)
            self.run_status.setText("WA · 运行失败")
            return
        lines = []
        for index, case in enumerate(result.cases, 1):
            lines.append(f"用例 {index}：{'AC' if case.passed else 'WA'}")
            if not case.passed:
                lines.append(f"输入：{format_value(list(cases[index - 1].args))}")
                lines.append(f"期望：{format_value(case.expected)}")
                lines.append(f"实际：{format_value(case.actual)}")
                if case.error:
                    lines.append(case.error)
        count = sum(case.passed for case in result.cases)
        self.console.setPlainText("\n".join(lines))
        accepted = bool(result.cases) and count == len(result.cases)
        self._color_verdict(accepted)
        self.run_status.setText(f"{'AC' if accepted else 'WA'} · {count}/{len(result.cases)} 用例通过")
        if accepted:
            unlocked = record_ac(self.store.state, self.current.number, date.today())
            self.store.save()
            self._update_progress()
            self._announce_trophies(unlocked)

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        if hasattr(self, "trophy_unlock"):
            self.trophy_unlock.reposition()

    def _toggle_done(self) -> None:
        if self.current:
            marked = self.store.toggle_completed(self.current.number)
            if marked:
                self.store.state["completed_dates"][str(self.current.number)] = date.today().isoformat()
            else:
                self.store.state["completed_dates"].pop(str(self.current.number), None)
            self._save_current()
            self._update_problem_actions()
            self._refresh_list()

    def _toggle_star(self) -> None:
        if self.current:
            self.store.toggle_starred(self.current.number)
            self._save_current()
            self._update_problem_actions()
            self._refresh_list()

    def _open_official(self) -> None:
        if self.current:
            QDesktopServices.openUrl(QUrl(self.current.url))

    def _pick_random(self) -> None:
        candidates = [problem for problem in PROBLEMS if self._matches(problem)]
        if not candidates:
            self.statusBar().showMessage("当前筛选条件下没有题目", 2500)
            return
        target = random.choice(candidates).number
        for row in range(self.problem_list.count()):
            if self.problem_list.item(row).data(Qt.ItemDataRole.UserRole) == target:
                self.problem_list.setCurrentRow(row)
                self.problem_list.scrollToItem(self.problem_list.item(row))
                return

    def keyPressEvent(self, event) -> None:  # type: ignore[override]
        if event.matches(QKeySequence.StandardKey.Save):
            self._save_current()
            event.accept()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self._save_current()
        event.accept()











