from PyQt6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QLabel,
    QHBoxLayout
)
from datetime import datetime


class HistoryPanel(QFrame):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QFrame{
                background:#263645;
                border-radius:12px;
            }
        """)

        self.layout_main = QVBoxLayout()

        self.layout_main.setContentsMargins(
            15,
            15,
            15,
            15
        )

        self.layout_main.setSpacing(10)

        self.title = QLabel("Журнал проверок участка")

        self.title.setStyleSheet("""
            font-size:16px;
            font-weight:700;
            color:white;
        """)

        self.layout_main.addWidget(self.title)

        self.setLayout(self.layout_main)

    def update_history(self, rows):

        while self.layout_main.count() > 1:

            item = self.layout_main.takeAt(1)

            if item.widget():
                item.widget().deleteLater()

        if not rows:

            empty = QLabel(
                "Записи отсутствуют"
            )

            empty.setStyleSheet("""
                color:#95a5a6;
                font-size:13px;
            """)

            self.layout_main.addWidget(empty)

            return

        for timestamp, viscosity, risk in rows:

            try:

                time_str = datetime.fromisoformat(
                    timestamp
                ).strftime("%d.%m.%Y %H:%M")

            except Exception:

                time_str = str(timestamp)

            if risk >= 5:
                status_text = "Критично"
                status_color = "#e74c3c"

            elif risk == 4:
                status_text = "Высокий риск"
                status_color = "#ff6b35"

            elif risk == 3:
                status_text = "Средний риск"
                status_color = "#f1c40f"

            elif risk == 2:
                status_text = "Низкий риск"
                status_color = "#3498db"

            elif risk == 1:
                status_text = "Очень низкий"
                status_color = "#2ecc71"

            else:
                status_text = "Минимальный"
                status_color = "#95a5a6"

            card = QFrame()

            card.setFixedHeight(70)

            card.setStyleSheet("""
                QFrame{
                    background:#34495e;
                    border-radius:10px;
                }
            """)

            layout = QHBoxLayout()

            layout.setContentsMargins(
                15,
                10,
                15,
                10
            )

            left = QVBoxLayout()

            title = QLabel(
                f"Проверка от {time_str}"
            )

            title.setStyleSheet("""
                color:white;
                font-size:13px;
                font-weight:700;
            """)

            details = QLabel(
                f"Прогнозная вязкость: {viscosity:.2f} мПа·с"
            )

            details.setStyleSheet("""
                color:#bdc3c7;
                font-size:12px;
            """)

            left.addWidget(title)
            left.addWidget(details)

            status = QLabel(status_text)

            status.setStyleSheet(f"""
                background:{status_color};
                color:white;
                border-radius:8px;
                padding:6px 12px;
                font-size:12px;
                font-weight:700;
            """)

            layout.addLayout(left)

            layout.addStretch()

            layout.addWidget(status)

            card.setLayout(layout)

            self.layout_main.addWidget(card)