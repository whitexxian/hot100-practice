"""Small Python-oriented editor widgets without external dependencies."""
from __future__ import annotations

import re

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QTextCharFormat, QSyntaxHighlighter
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget


class PythonHighlighter(QSyntaxHighlighter):
    """Highlight common Python lexical elements for a lightweight local editor."""

    def __init__(self, document) -> None:
        super().__init__(document)
        self.rules: list[tuple[re.Pattern[str], QTextCharFormat]] = []
        self._add_rule(r"\b(and|as|assert|async|await|break|class|continue|def|del|elif|else|except|False|finally|for|from|global|if|import|in|is|lambda|None|nonlocal|not|or|pass|raise|return|True|try|while|with|yield)\b", "#c678dd", bold=True)
        self._add_rule(r"\b(int|str|list|dict|set|tuple|float|bool|len|range|enumerate|zip|map|filter|sum|min|max|print|input|sorted|reversed)\b", "#56b6c2")
        self._add_rule(r"\b\d+(?:\.\d+)?\b", "#d19a66")
        self._add_rule(r"#[^\n]*", "#7f848e")
        self._add_rule(r"(?:'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")", "#98c379")

    def _add_rule(self, pattern: str, color: str, bold: bool = False) -> None:
        style = QTextCharFormat()
        style.setForeground(QColor(color))
        if bold:
            style.setFontWeight(QFont.Weight.Bold)
        self.rules.append((re.compile(pattern), style))

    def highlightBlock(self, text: str) -> None:  # type: ignore[override]
        for pattern, style in self.rules:
            for match in pattern.finditer(text):
                self.setFormat(match.start(), match.end() - match.start(), style)


class LineNumberArea(QWidget):
    def __init__(self, editor: "CodeEditor") -> None:
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self) -> QSize:  # type: ignore[override]
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event) -> None:  # type: ignore[override]
        self.editor.paint_line_numbers(event)


class CodeEditor(QPlainTextEdit):
    """Python editor with line numbers, syntax colours and simple auto-indent."""

    def __init__(self) -> None:
        super().__init__()
        self.line_number_area = LineNumberArea(self)
        self.highlighter = PythonHighlighter(self.document())
        self._gutter_background = QColor("#eef2f7")
        self._gutter_foreground = QColor("#64748b")
        self._current_line_background = QColor("#f1f5f9")
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
        self.blockCountChanged.connect(lambda _count: self.update_line_number_area_width())
        self.updateRequest.connect(self._update_line_number_area)
        self.cursorPositionChanged.connect(self._highlight_current_line)
        self.update_line_number_area_width()
        self._highlight_current_line()

    def line_number_area_width(self) -> int:
        digits = len(str(max(1, self.blockCount())))
        return 14 + self.fontMetrics().horizontalAdvance("9") * digits

    def update_line_number_area_width(self) -> None:
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def _update_line_number_area(self, rect: QRect, dy: int) -> None:
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        contents = self.contentsRect()
        self.line_number_area.setGeometry(QRect(contents.left(), contents.top(), self.line_number_area_width(), contents.height()))

    def paint_line_numbers(self, event) -> None:
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), self._gutter_background)
        block = self.firstVisibleBlock()
        number = block.blockNumber() + 1
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                painter.setPen(self._gutter_foreground)
                painter.drawText(0, top, self.line_number_area.width() - 5, self.fontMetrics().height(), Qt.AlignmentFlag.AlignRight, str(number))
            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            number += 1

    def _highlight_current_line(self) -> None:
        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(self._current_line_background)
        selection.format.setProperty(QTextCharFormat.Property.FullWidthSelection, True)
        selection.cursor = self.textCursor()
        selection.cursor.clearSelection()
        self.setExtraSelections([selection])

    def set_gutter_colors(self, background: str, foreground: str, current_line: str) -> None:
        self._gutter_background = QColor(background)
        self._gutter_foreground = QColor(foreground)
        self._current_line_background = QColor(current_line)
        self.line_number_area.update()
        self._highlight_current_line()

    def keyPressEvent(self, event) -> None:  # type: ignore[override]
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            cursor = self.textCursor()
            prefix = cursor.block().text()[:cursor.positionInBlock()]
            indentation = re.match(r"^[ \t]*", prefix).group(0)
            if prefix.rstrip().endswith(":"):
                indentation += "    "
            cursor.insertText("\n" + indentation)
            return
        if event.key() == Qt.Key.Key_Tab and not self.textCursor().hasSelection():
            self.textCursor().insertText("    ")
            return
        super().keyPressEvent(event)




