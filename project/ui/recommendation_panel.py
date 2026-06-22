from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt

RISK_NAMES = {
0: "Минимальный",
1: "Очень низкий",
2: "Низкий",
3: "Средний",
4: "Высокий",
5: "Очень высокий"
}

class RecommendationPanel(QFrame):

    def __init__(self):
        super().__init__()

        self.setMinimumWidth(340)

        self.setStyleSheet("""
            QFrame{
                background:#27323a;
                border-radius:12px;
            }
    
            QLabel{
                background:transparent;
            }
        """)

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            14,
            12,
            14,
            12
        )

        layout.setSpacing(6)

        title = QLabel(
            "Поддержка принятия решений"
        )

        title.setStyleSheet("""
            color:white;
            font-size:16px;
            font-weight:700;
        """)

        layout.addWidget(title)

        self.actions_title = QLabel(
            "Действия оператора"
        )

        self.actions_title.setStyleSheet("""
            color:#55efc4;
            font-size:12px;
            font-weight:700;
        """)

        layout.addWidget(
            self.actions_title
        )

        self.actions = QLabel()

        self.actions.setWordWrap(True)

        self.actions.setStyleSheet("""
            color:white;
            font-size:11px;
        """)

        layout.addWidget(
            self.actions
        )

        self.reasons_title = QLabel(
            "Причины"
        )

        self.reasons_title.setStyleSheet("""
            color:#74b9ff;
            font-size:12px;
            font-weight:700;
        """)

        layout.addWidget(
            self.reasons_title
        )

        self.reasons = QLabel()

        self.reasons.setWordWrap(True)

        self.reasons.setStyleSheet("""
            color:#dfe6e9;
            font-size:11px;
        """)

        layout.addWidget(
            self.reasons
        )

        self.forecast_title = QLabel(
            "Прогноз"
        )

        self.forecast_title.setStyleSheet("""
            color:#ffeaa7;
            font-size:12px;
            font-weight:700;
        """)

        layout.addWidget(
            self.forecast_title
        )

        self.forecast = QLabel()

        self.forecast.setWordWrap(True)

        self.forecast.setStyleSheet("""
            color:white;
            font-size:11px;
            font-weight:600;
        """)

        layout.addWidget(
            self.forecast
        )

        layout.addStretch()

    def update_panel(
        self,
        data,
        viscosity,
        risk,
        recommendations
    ):

        paraffin = data.get(
            "Содержание парафинов, %",
            0
        )

        water = data.get(
            "Обводненность, %",
            0
        )

        temperature = data.get(
            "Температура, t",
            0
        )

        reasons = []

        if viscosity > 500:
            reasons.append(
                f"• Вязкость {viscosity:.0f} мПа·с"
            )

        if paraffin > 8:
            reasons.append(
                f"• Парафины {paraffin:.1f}%"
            )

        if temperature < 20:
            reasons.append(
                f"• Температура {temperature:.1f} °C"
            )

        if water > 15:
            reasons.append(
                f"• Обводненность {water:.1f}%"
            )

        if not reasons:
            reasons.append(
                "• Существенных отклонений не выявлено"
            )

        self.reasons.setText(
            "\n".join(reasons)
        )

        wat = data.get(
            "WAT, °C (Температура начала кристаллизации парафинов)",
            25
        )

        target_temp = max(
            25,
            wat + 5
        )

        if risk <= 1:
            inhibitor = 50
        elif risk == 2:
            inhibitor = 100
        elif risk == 3:
            inhibitor = 150
        elif risk == 4:
            inhibitor = 250
        else:
            inhibitor = 350

        self.actions.setText(
            "\n".join([
                f"• Подогрев до {target_temp:.0f} °C",
                f"• Ингибитор АСПО {inhibitor} г/т",
                "• Контроль давления",
                "• Диагностика участка"
            ])
        )

        predicted_viscosity = max(
            viscosity * 0.65,
            50
        )

        predicted_risk = max(
            risk - 2,
            0
        )

        self.forecast.setText(
            f"Вязкость: {viscosity:.0f} → "
            f"{predicted_viscosity:.0f} мПа·с\n"
            f"Риск: {RISK_NAMES[risk]} → "
            f"{RISK_NAMES[predicted_risk]}"
        )

