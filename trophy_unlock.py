"""Original, unobtrusive trophy unlock animation for the local desktop app."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QParallelAnimationGroup, QPoint, QPropertyAnimation, QTimer
from PySide6.QtWidgets import QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QVBoxLayout

from achievements import Trophy
from trophy_icons import trophy_icon


class TrophyUnlock(QFrame):
    def __init__(self, parent) -> None:
        super().__init__(parent)
        self.setObjectName("trophyUnlock")
        self.setStyleSheet("""
            QFrame#trophyUnlock { background: #172334; border: 1px solid #b5c8de;
                                  border-radius: 12px; }
            QFrame#trophyUnlock QLabel { color: #f5f8ff; background: transparent; border: none; }
        """)
        self.setFixedSize(330, 86)
        row = QHBoxLayout(self)
        self.icon = QLabel()
        self.icon.setFixedSize(64, 64)
        row.addWidget(self.icon)
        column = QVBoxLayout()
        self.heading = QLabel("奖杯已解锁")
        self.heading.setStyleSheet("font-size: 12px; color: #bbd4ef;")
        self.title = QLabel()
        self.title.setStyleSheet("font-size: 17px; font-weight: bold;")
        column.addWidget(self.heading)
        column.addWidget(self.title)
        row.addLayout(column, 1)
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        self._queue: list[Trophy] = []
        self._playing = False
        self._animation = None
        self._dismiss_timer = QTimer(self)
        self._dismiss_timer.setSingleShot(True)
        self._dismiss_timer.timeout.connect(self._fade_out)
        self.hide()

    def enqueue(self, trophies: list[Trophy]) -> None:
        self._queue.extend(trophies)
        if not self._playing:
            self._next()

    def reposition(self) -> None:
        if self._playing:
            self.move(max(8, self.parentWidget().width() - self.width() - 24), 64)

    def _next(self) -> None:
        if not self._queue:
            self._playing = False
            self.hide()
            return
        self._playing = True
        trophy = self._queue.pop(0)
        self.icon.setPixmap(trophy_icon(trophy.tier).pixmap(64, 64))
        self.title.setText(f"{trophy.tier} · {trophy.title}")
        target = QPoint(max(8, self.parentWidget().width() - self.width() - 24), 64)
        self.move(target + QPoint(0, -25))
        self.effect.setOpacity(0)
        self.show()
        self.raise_()
        group = QParallelAnimationGroup(self)
        slide = QPropertyAnimation(self, b"pos", group)
        slide.setStartValue(self.pos())
        slide.setEndValue(target)
        slide.setDuration(420)
        slide.setEasingCurve(QEasingCurve.Type.OutCubic)
        fade = QPropertyAnimation(self.effect, b"opacity", group)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        fade.setDuration(420)
        group.addAnimation(slide)
        group.addAnimation(fade)
        self._animation = group
        group.start()
        self._dismiss_timer.start(2600)

    def _fade_out(self) -> None:
        fade = QPropertyAnimation(self.effect, b"opacity", self)
        fade.setStartValue(self.effect.opacity())
        fade.setEndValue(0.0)
        fade.setDuration(360)
        fade.finished.connect(self._next)
        self._animation = fade
        fade.start()

