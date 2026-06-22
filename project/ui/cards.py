from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel


from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt


class Card(QFrame):

    def __init__(self, title):
        super().__init__()

        self.setMinimumHeight(70)

        self.setStyleSheet("""
            QFrame{
                background:#263645;
                border-radius:12px;
            }
        """)

        layout = QVBoxLayout()

        layout.setContentsMargins(15, 10, 15, 10)

        self.title = QLabel(title)

        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title.setStyleSheet("""
            color:#95a5a6;
            font-size:12px;
            font-weight:600;
        """)

        self.value = QLabel("—")

        self.value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.value.setStyleSheet("""
            color:white;
            font-size:22px;
            font-weight:800;
        """)

        layout.addWidget(self.title)
        layout.addWidget(self.value)

        self.setLayout(layout)


class AnalyticsCard(QFrame):
    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                border-radius: 10px;
                padding: 10px;
            }
        """)

        layout = QVBoxLayout()

        self.title = QLabel("Аналитика ML")
        self.content = QLabel("")

        self.content.setWordWrap(True)

        layout.addWidget(self.title)
        layout.addWidget(self.content)

        self.setLayout(layout)