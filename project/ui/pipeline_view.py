from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QPen, QColor, QFont
from PyQt6.QtCore import Qt


class PipelineView(QWidget):
    def __init__(self, callback, get_state_callback=None):
        super().__init__()

        self.callback = callback
        self.get_state = get_state_callback

        self.sections = [
            "0-50", "50-100", "100-150", "150-200",
            "200-250", "250-300", "300-350",
            "350-400", "400-450", "450-500"
        ]

        self.selected = "0-50"
        self.setMinimumHeight(110)

    def get_color(self, section):
        if not self.get_state:
            return QColor("#bdc3c7")

        state = self.get_state(section)

        if state == 0:
            return QColor("#2ecc71")  # green
        elif state == 1:
            return QColor("#f1c40f")  # yellow
        else:
            return QColor("#e74c3c")  # red

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        margin = 40
        y = h // 2

        count = len(self.sections)
        if count < 2:
            return

        step = (w - 2 * margin) / (count - 1)

        # линия
        pen = QPen(QColor("#7f8c8d"))
        pen.setWidth(3)
        painter.setPen(pen)

        for i in range(count - 1):
            x1 = margin + i * step
            x2 = margin + (i + 1) * step
            painter.drawLine(int(x1), y, int(x2), y)

        # узлы
        for i, section in enumerate(self.sections):
            x = margin + i * step

            color = self.get_color(section)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawEllipse(int(x - 7), int(y - 7), 14, 14)

            # выделение выбранного
            if section == self.selected:
                painter.setPen(QPen(QColor("white"), 2))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(int(x - 10), int(y - 10), 20, 20)

            # подпись
            painter.setPen(QColor("#ecf0f1"))
            painter.setFont(QFont("Arial", 8))
            painter.drawText(int(x - 20), int(y + 28), section)

    def mousePressEvent(self, event):
        w = self.width()
        margin = 40

        count = len(self.sections)
        step = (w - 2 * margin) / (count - 1)

        click_x = event.position().x()

        for i, section in enumerate(self.sections):
            x = margin + i * step

            if abs(click_x - x) < 14:
                self.selected = section
                self.callback(section)
                self.update()
                break