"""Original four-tier trophy icons, drawn locally without copyrighted artwork."""
from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap


_COLORS = {
    "铜奖杯": ("#f6c68d", "#b87333", "#633915"),
    "银奖杯": ("#ffffff", "#a9b8c7", "#54687b"),
    "金奖杯": ("#fff3ab", "#e9ae32", "#996318"),
    "白金奖杯": ("#ffffff", "#bce9f6", "#6b83b9"),
}


def trophy_icon(tier: str, earned: bool = True) -> QIcon:
    """Return a metallic cup icon; locked cups remain recognizable but subdued."""
    light, middle, dark = _COLORS[tier]
    image = QPixmap(64, 64)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    if not earned:
        painter.setOpacity(0.32)
    gradient = QLinearGradient(14, 7, 52, 47)
    gradient.setColorAt(0, QColor(light))
    gradient.setColorAt(0.52, QColor(middle))
    gradient.setColorAt(1, QColor(dark))
    painter.setPen(QPen(QColor(dark), 1.5))
    painter.setBrush(gradient)

    # Open handles flank a rounded bowl, followed by a stem and stepped plinth.
    for left in (True, False):
        handle = QPainterPath(QPointF(15 if left else 49, 14))
        if left:
            handle.cubicTo(0, 8, 3, 38, 20, 35)
            handle.lineTo(22, 29)
            handle.cubicTo(11, 32, 9, 20, 15, 20)
        else:
            handle.cubicTo(64, 8, 61, 38, 44, 35)
            handle.lineTo(42, 29)
            handle.cubicTo(53, 32, 55, 20, 49, 20)
        handle.closeSubpath()
        painter.drawPath(handle)
    bowl = QPainterPath(QPointF(13, 10))
    bowl.lineTo(51, 10)
    bowl.cubicTo(50, 30, 45, 39, 33, 41)
    bowl.cubicTo(21, 39, 14, 30, 13, 10)
    bowl.closeSubpath()
    painter.drawPath(bowl)
    painter.drawRoundedRect(29, 40, 6, 9, 2, 2)
    painter.drawRoundedRect(21, 48, 22, 5, 2, 2)
    painter.drawRoundedRect(15, 53, 34, 6, 2, 2)

    # A small crest gives the cup a readable detail even at toolbar size.
    crest = QPainterPath(QPointF(32, 19))
    for x, y in ((34, 25), (40, 25), (35, 29), (37, 35), (32, 31),
                 (27, 35), (29, 29), (24, 25), (30, 25)):
        crest.lineTo(x, y)
    crest.closeSubpath()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(dark))
    painter.drawPath(crest)
    painter.end()
    return QIcon(image)
