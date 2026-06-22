from PyQt6.QtWidgets import *
from PyQt6.QtCore import QTimer

from ui.pipeline_view import PipelineView
from ui.header import Header
from ui.cards import Card
from ui.history_panel import HistoryPanel

from data_simulator import get_data
from ml_models import predict
from decision import get_recommendations

from db import (
    init_db,
    get_sites,
    save_measurement,
    get_history
)

SAVE_INTERVAL_MS = 5 * 60 * 1000


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        init_db()

        self.current_section = "0-50"
        self.section_cache = {}

        self.setWindowTitle(
            "Мониторинг нефтепровода"
        )

        self.setGeometry(
            150,
            150,
            1200,
            850
        )

        self.setStyleSheet("""
            QWidget{
                background:#1e272e;
                color:white;
            }
        """)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        scroll.setWidget(content)

        self.main_layout = QVBoxLayout(content)

        root = QVBoxLayout(self)
        root.addWidget(scroll)

        self.main_layout.addWidget(
            Header()
        )


        self.pipeline = PipelineView(
            self.on_section_selected,
            self.get_section_state
        )

        self.pipeline.setMinimumHeight(90)

        self.main_layout.addWidget(
            self.pipeline
        )

        self.kpi_layout = QHBoxLayout()

        self.viscosity_card = Card(
            "Вязкость"
        )

        self.risk_card = Card(
            "Риск"
        )

        self.deposit_card = Card(
            "Отложения"
        )

        self.kpi_layout.addWidget(
            self.viscosity_card
        )

        self.kpi_layout.addWidget(
            self.risk_card
        )

        self.kpi_layout.addWidget(
            self.deposit_card
        )

        self.main_layout.addLayout(
            self.kpi_layout
        )

        middle = QHBoxLayout()

        self.params_container = QFrame()

        self.params_container.setStyleSheet("""
            QFrame{
                background:#2c3e50;
                border-radius:10px;
            }
        """)

        self.params_layout = QGridLayout()
        self.params_layout.setSpacing(4)

        self.params_container.setLayout(
            self.params_layout
        )

        middle.addWidget(
            self.params_container,
            2
        )

        from ui.recommendation_panel import RecommendationPanel

        self.recommendation_panel = (
            RecommendationPanel()
        )

        middle.addWidget(
            self.recommendation_panel,
            1
        )

        self.main_layout.addLayout(
            middle
        )

        self.history_panel = HistoryPanel()

        self.main_layout.addWidget(
            self.history_panel
        )

        self.ui_timer = QTimer()
        self.ui_timer.timeout.connect(
            self.update_ui
        )
        self.ui_timer.start(3000)

        self.predict_timer = QTimer()
        self.predict_timer.timeout.connect(
            self.recalculate_all_sections
        )
        self.predict_timer.start(
            SAVE_INTERVAL_MS
        )

        self.recalculate_all_sections()

    def recalculate_all_sections(self):

        self.section_cache.clear()

        for site_id, section_name in get_sites():

            data = get_data(section_name)

            viscosity, risk = predict(data)

            recommendations = get_recommendations(
                viscosity,
                risk,
                data.get(
                    "Температура, t",
                    0
                ),
                data.get(
                    "Давление, Мпа",
                    0
                )
            )

            self.section_cache[
                section_name
            ] = {
                "data": data,
                "viscosity": viscosity,
                "risk": risk,
                "recommendations":
                    recommendations
            }

            save_measurement(
                site_id,
                data,
                viscosity,
                risk,
                recommendations
            )

        self.pipeline.update()
        self.update_ui()

    def get_section_state(self, section):

        cached = self.section_cache.get(
            section
        )

        if not cached:
            return 0

        risk = cached["risk"]

        if risk >= 4:
            return 2

        if risk >= 2:
            return 1

        return 0

    def on_section_selected(
        self,
        section
    ):
        self.current_section = section
        self.pipeline.selected = section
        self.update_ui()

    def get_deposit_type(self, data):

        paraffin = data.get(
            "Содержание парафинов, %",
            0
        )

        asphaltenes = data.get(
            "Содержание асфальтенов, %",
            0
        )

        resins = data.get(
            "Содержание смол, %",
            0
        )

        if paraffin >= 9:
            return "Парафиновые"

        if asphaltenes >= 6:
            return "Асфальтеновые"

        if resins >= 12:
            return "Смолистые"

        return "Смешанные"

    def update_ui(self):

        cached = self.section_cache.get(
            self.current_section
        )

        if not cached:
            return

        data = cached["data"]
        viscosity = cached["viscosity"]
        risk = cached["risk"]
        recommendations = cached[
            "recommendations"
        ]
        self.viscosity_card.value.setText(
            f"{viscosity:.0f}"
        )

        risk_names = {
            0: "Минимальный",
            1: "Очень низкий",
            2: "Низкий",
            3: "Средний",
            4: "Высокий",
            5: "Очень высокий"
        }

        self.risk_card.value.setText(
            risk_names.get(risk, str(risk))
        )

        self.deposit_card.value.setText(
            self.get_deposit_type(data)
        )

        while self.params_layout.count():

            item = self.params_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        row = 0
        col = 0

        for key, value in data.items():

            card = QFrame()

            card.setFixedHeight(30)

            card.setStyleSheet("""
                    QFrame{
                        background:#3b4c5c;
                        border-radius:4px;
                    }
                """)

            layout = QHBoxLayout(card)

            layout.setContentsMargins(
                4,
                0,
                4,
                0
            )

            layout.setSpacing(4)

            key_label = QLabel(str(key))

            key_label.setStyleSheet("""
                    font-size:10px;
                    color:#95a5a6;
                """)

            if isinstance(
                    value,
                    (float, int)
            ):
                value_text = (
                    f"{value:.2f}"
                )
            else:
                value_text = str(value)

            value_label = QLabel(
                value_text
            )

            value_label.setStyleSheet("""
                    font-size:11px;
                    font-weight:bold;
                    color:white;
                """)

            layout.addWidget(
                key_label
            )

            layout.addStretch()

            layout.addWidget(
                value_label
            )

            self.params_layout.addWidget(
                card,
                row,
                col
            )

            col += 1

            if col == 3:
                col = 0
                row += 1


        rows = get_history(
            self.current_section,
            limit=6
        )

        self.recommendation_panel.update_panel(
            data,
            viscosity,
            risk,
            recommendations
        )

        self.history_panel.update_history(
            rows
        )

    def save_all_sections_to_db(self):
        pass

    def get_site_id(
            self,
            section_name
    ):

        for site_id, name in get_sites():

            if name == section_name:
                return site_id

        return None