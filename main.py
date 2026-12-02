"""Standalone local Hot 100 practice desktop application."""
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QFont, QKeySequence
from PySide6.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QSplitter,
    QTextEdit, QToolBar, QVBoxLayout, QWidget,
)

from problems import PROBLEMS, Problem
from storage import ProgressStore
from app_window import Hot100Window as PracticeWindow
from judge_worker import run_worker

APP_DIR = Path(__file__).resolve().parent
STATE_PATH = APP_DIR / "hot100_progress.json"
DIFFICULTIES = ("全部难度", "简单", "中等", "困难")
STATUS_OPTIONS = ("全部状态", "未完成", "已完成", "已收藏")


class Hot100Window(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.store = ProgressStore(STATE_PATH)
        self.current: Problem | None = None
        self._loading = False
        self.setWindowTitle("Hot 100 本地刷题")
        self.resize(1380, 840)
        self.setMinimumSize(980, 620)
        self._build_ui()
        self._refresh_list()

    def _build_ui(self) -> None:
        toolbar = QToolBar("操作")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        self.search = QLineEdit()
        self.search.setPlaceholderText("搜索题号、中文名、英文名或标签")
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

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(12, 8, 12, 12)
        self.progress = QLabel()
        self.progress.setObjectName("progress")
        layout.addWidget(self.progress)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.problem_list = QListWidget()
        self.problem_list.setMinimumWidth(315)
        self.problem_list.currentItemChanged.connect(self._select_problem)
        splitter.addWidget(self.problem_list)
        splitter.addWidget(self._make_detail())
        splitter.setSizes([370, 1000])
        layout.addWidget(splitter, 1)
        self.setCentralWidget(root)
        self.setStyleSheet("""
            QMainWindow { background: #f6f8fb; }
            QToolBar { padding: 7px; spacing: 7px; background: white; border-bottom: 1px solid #dce3ed; }
            QLineEdit, QComboBox, QTextEdit, QListWidget { background: white; border: 1px solid #dce3ed; border-radius: 6px; padding: 6px; }
            QLineEdit { min-width: 300px; } QListWidget::item { padding: 8px; border-radius: 4px; }
            QListWidget::item:selected { background: #dbeafe; color: #172554; }
            QPushButton { background: #2563eb; color: white; border: none; border-radius: 6px; padding: 7px 12px; font-weight: 600; }
            QPushButton:hover { background: #1d4ed8; } QPushButton#secondary { background: #e8edf5; color: #1e293b; }
            QLabel#title { font-size: 21px; font-weight: 700; color: #0f172a; }
            QLabel#meta, QLabel#progress { color: #475569; } QLabel#summary { color: #1e293b; font-size: 14px; }
        """)

    @staticmethod
    def _action(text: str, handler) -> QAction:
        action = QAction(text)
        action.triggered.connect(handler)
        return action

    def _make_detail(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        self.title = QLabel("从左侧选择一道题")
        self.title.setObjectName("title")
        self.meta = QLabel()
        self.meta.setObjectName("meta")
        self.summary = QLabel("本应用提供本地原创题意摘要；可通过官方链接查看完整题目。")
        self.summary.setObjectName("summary")
        self.summary.setWordWrap(True)
        layout.addWidget(self.title)
        layout.addWidget(self.meta)
        layout.addWidget(self.summary)
        actions = QHBoxLayout()
        self.done_button = QPushButton("标记完成")
        self.done_button.clicked.connect(self._toggle_done)
        self.star_button = QPushButton("☆ 收藏")
        self.star_button.setObjectName("secondary")
        self.star_button.clicked.connect(self._toggle_star)
        self.official_button = QPushButton("打开 LeetCode 官方题目 ↗")
        self.official_button.setObjectName("secondary")
        self.official_button.clicked.connect(self._open_official)
        actions.addWidget(self.done_button)
        actions.addWidget(self.star_button)
        actions.addWidget(self.official_button)
        actions.addStretch()
        layout.addLayout(actions)
        layout.addWidget(QLabel("我的思路 / 笔记"))
        self.notes = QTextEdit()
        self.notes.setPlaceholderText("记录关键思路、边界条件与复盘结论……")
        self.notes.textChanged.connect(self._on_text_changed)
        layout.addWidget(self.notes, 1)
        layout.addWidget(QLabel("Python 代码草稿（Ctrl+S 保存）"))
        self.code = QTextEdit()
        self.code.setAcceptRichText(False)
        self.code.setFont(QFont("Consolas", 11))
        self.code.textChanged.connect(self._on_text_changed)
        layout.addWidget(self.code, 2)
        return panel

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

    def _update_progress(self) -> None:
        done = sum(self.store.completed(problem.number) for problem in PROBLEMS)
        starred = sum(self.store.starred(problem.number) for problem in PROBLEMS)
        self.progress.setText(f"学习进度：{done} / {len(PROBLEMS)} 已完成   ·   {starred} 已收藏")

    def _select_problem(self, item: QListWidgetItem | None, _previous: QListWidgetItem | None) -> None:
        if item is None:
            return
        self._save_current()
        number = item.data(Qt.ItemDataRole.UserRole)
        self.current = PROBLEMS[number - 1]
        self._loading = True
        problem = self.current
        self.title.setText(f"{problem.number}. {problem.title}  ·  {problem.title_en}")
        self.meta.setText(f"{problem.difficulty}   |   {'  ·  '.join(problem.tags)}")
        self.summary.setText(problem.summary)
        self.notes.setPlainText(self.store.text("notes", problem.number))
        self.code.setPlainText(self.store.text("code", problem.number) or problem.starter_code)
        self._loading = False
        self._update_problem_actions()

    def _update_problem_actions(self) -> None:
        if self.current is None:
            return
        number = self.current.number
        self.done_button.setText("取消完成" if self.store.completed(number) else "标记完成")
        self.star_button.setText("★ 已收藏" if self.store.starred(number) else "☆ 收藏")

    def _on_text_changed(self) -> None:
        if not self._loading:
            self._save_current()

    def _save_current(self) -> None:
        if self.current is None or self._loading:
            return
        self.store.set_text("notes", self.current.number, self.notes.toPlainText())
        self.store.set_text("code", self.current.number, self.code.toPlainText())
        try:
            self.store.save()
            self.statusBar().showMessage("已保存到本地", 1200)
        except OSError as error:
            QMessageBox.warning(self, "保存失败", f"无法写入本地进度文件：\n{error}")

    def _toggle_done(self) -> None:
        if self.current is None:
            return
        self.store.toggle_completed(self.current.number)
        self._save_current()
        self._update_problem_actions()
        self._refresh_list()

    def _toggle_star(self) -> None:
        if self.current is None:
            return
        self.store.toggle_starred(self.current.number)
        self._save_current()
        self._update_problem_actions()
        self._refresh_list()

    def _open_official(self) -> None:
        if self.current:
            QDesktopServices.openUrl(QUrl(self.current.url))

    def _pick_random(self) -> None:
        import random
        candidates = [problem for problem in PROBLEMS if self._matches(problem)]
        if not candidates:
            self.statusBar().showMessage("当前筛选条件下没有题目", 2500)
            return
        target = random.choice(candidates).number
        for row in range(self.problem_list.count()):
            if self.problem_list.item(row).data(Qt.ItemDataRole.UserRole) == target:
                self.problem_list.setCurrentRow(row)
                self.problem_list.scrollToItem(self.problem_list.item(row))
                break

    def keyPressEvent(self, event) -> None:  # type: ignore[override]
        if event.matches(QKeySequence.StandardKey.Save):
            self._save_current()
            event.accept()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self._save_current()
        event.accept()


def main() -> None:
    if getattr(sys, "frozen", False) and len(sys.argv) == 4 and sys.argv[1] == "--hot100-judge-worker":
        run_worker(sys.argv[2], sys.argv[3])
        return
    app = QApplication(sys.argv)
    app.setApplicationName("")
    chinese_font = QFont()
    chinese_font.setFamilies(["Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI", "Arial"])
    app.setFont(chinese_font)
    window = PracticeWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()



