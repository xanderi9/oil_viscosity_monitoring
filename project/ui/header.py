from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel
from PyQt6.QtCore import QTimer, QTime


class Header(QFrame):

    def __init__(self):
        super().__init__()

        self.setFixedHeight(42)

        self.setStyleSheet("""
            QFrame{
                background:transparent;
            }
        """)

        layout = QHBoxLayout(self)

        layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        layout.setSpacing(15)

        # Заголовок

        self.title = QLabel(
            "Мониторинг нефтепровода"
        )

        self.title.setStyleSheet("""
            color:white;
            font-size:22px;
            font-weight:800;
        """)

        layout.addWidget(self.title)

        layout.addStretch()

        # Статус

        self.status = QLabel("●")

        self.status.setStyleSheet("""
            color:#2ecc71;
            font-size:14px;
            font-weight:bold;
        """)

        layout.addWidget(self.status)

        self.status_text = QLabel(
            "Активна"
        )

        self.status_text.setStyleSheet("""
            color:#dfe6e9;
            font-size:12px;
            font-weight:600;
        """)

        layout.addWidget(
            self.status_text
        )

        layout.addSpacing(15)

        # Время

        self.time_label = QLabel()

        self.time_label.setStyleSheet("""
            color:#00d2ff;
            font-size:18px;
            font-weight:700;
        """)

        layout.addWidget(
            self.time_label
        )

        self.timer = QTimer()

        self.timer.timeout.connect(
            self.update_time
        )

        self.timer.start(1000)

        self.update_time()

    def update_time(self):

        self.time_label.setText(
            QTime.currentTime().toString(
                "HH:mm:ss"
            )
        )