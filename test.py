import sys
import joblib
import pandas as pd
import numpy as np
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

# Константы
RISK_MAPPING = {
    0: 'Очень низкий',
    1: 'Низкий',
    2: 'Средний',
    3: 'Высокий',
    4: 'Очень высокий'
}

RISK_COLORS = {
    'Очень низкий': '#2E86AB',
    'Низкий': '#A23B72',
    'Средний': '#F18F01',
    'Высокий': '#C73E1D',
    'Очень высокий': '#8B1E3F'
}

# Типовые сценарии
SCENARIOS = {
    'Легкая нефть': {
        'Плотность, кг/м³': 830.0,
        'Температура, t': 45.0,
        'WAT, °C (Температура начала кристаллизации парафинов)': 25.0,
        'PP, Pour Point (Температура застывания) °C': 10.0,
        'Точка гелеобразования, °C': 13.0,
        'Предел текучести, Па': 10.0,
        'обводненность': 2.0,
        'Содержание парафинов, %': 2.5,
        'Содержание смол, %': 3.0,
        'Содержание асфальтенов, %': 1.5,
        'С/А': 2.0,
        'Скорость сдвига, 1/с': 200.0,
        'Давление, Мпа': 0.5,
        'ИСУ': 0.5,
        'NPF': 0.8,
        'Тип вязкости (равновесная / кажущаяся)': 'равновесная',
        'Ньютоновская жидкость?': 'Да'
    },
    'Средняя нефть': {
        'Плотность, кг/м³': 860.0,
        'Температура, t': 30.0,
        'WAT, °C (Температура начала кристаллизации парафинов)': 32.0,
        'PP, Pour Point (Температура застывания) °C': 5.0,
        'Точка гелеобразования, °C': 8.0,
        'Предел текучести, Па': 50.0,
        'обводненность': 10.0,
        'Содержание парафинов, %': 6.0,
        'Содержание смол, %': 8.0,
        'Содержание асфальтенов, %': 4.0,
        'С/А': 2.0,
        'Скорость сдвига, 1/с': 50.0,
        'Давление, Мпа': 1.2,
        'ИСУ': 1.5,
        'NPF': 1.9,
        'Тип вязкости (равновесная / кажущаяся)': 'равновесная',
        'Ньютоновская жидкость?': 'Нет'
    },
    'Тяжелая нефть': {
        'Плотность, кг/м³': 920.0,
        'Температура, t': 15.0,
        'WAT, °C (Температура начала кристаллизации парафинов)': 38.0,
        'PP, Pour Point (Температура застывания) °C': 18.0,
        'Точка гелеобразования, °C': 22.0,
        'Предел текучести, Па': 200.0,
        'обводненность': 25.0,
        'Содержание парафинов, %': 9.0,
        'Содержание смол, %': 18.0,
        'Содержание асфальтенов, %': 8.0,
        'С/А': 2.25,
        'Скорость сдвига, 1/с': 5.0,
        'Давление, Мпа': 2.5,
        'ИСУ': 3.8,
        'NPF': 3.4,
        'Тип вязкости (равновесная / кажущаяся)': 'кажущаяся',
        'Ньютоновская жидкость?': 'Нет'
    }
}


class OilMonitorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.viscosity_model = None
        self.risk_model = None
        self.inputs = {}
        self.comboboxes = {}
        self.field_mapping = {
            'Плотность, кг/м³': 'Плотность, кг/м³',
            'Тем-ра t, °C': 'Температура, t',
            'Давление, МПа': 'Давление, Мпа',
            'Парафины, %': 'Содержание парафинов, %',
            'Асфальтены, %': 'Содержание асфальтенов, %',
            'Смолы, %': 'Содержание смол, %',
            'С/А': 'С/А',
            'Скорость сдвига, 1/с': 'Скорость сдвига, 1/с',
            'Тип вязкости': 'Тип вязкости (равновесная / кажущаяся)',
            'Ньютоновская?': 'Ньютоновская жидкость?',
            'WAT, °C': 'WAT, °C (Температура начала кристаллизации парафинов)',
            'PP, °C': 'PP, Pour Point (Температура застывания) °C',
            'Точка гелеобр., °C': 'Точка гелеобразования, °C',
            'Предел текучести, Па': 'Предел текучести, Па',
            'Обводненность, %': 'обводненность',
            'ИСУ': 'ИСУ',
            'NPF': 'NPF'
        }
        self.reverse_mapping = {v: k for k, v in self.field_mapping.items()}
        self.initUI()
        self.load_models()

    def initUI(self):
        """Инициализация интерфейса"""
        self.setWindowTitle('Мониторинг параметров нефти (MVP)')
        self.setGeometry(50, 50, 1400, 850)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(20)

        # ========== ЛЕВАЯ ПАНЕЛЬ ==========
        left_panel = QWidget()
        left_panel.setMaximumWidth(650)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(10)

        # Заголовок
        title = QLabel("Входные параметры")
        title.setStyleSheet("font-size: 18pt; font-weight: bold; color: #3498db; margin: 5px;")
        left_layout.addWidget(title)

        # Группа 1: Физические свойства
        phys_group = QGroupBox("Физические свойства")
        phys_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 12pt; }")
        phys_layout = QGridLayout()
        phys_layout.setVerticalSpacing(8)

        phys_fields = [
            ('Плотность, кг/м³', '870.0'),
            ('Тем-ра t, °C', '25.0'),
            ('Давление, МПа', '1.0')
        ]

        for i, (label, default) in enumerate(phys_fields):
            lbl = QLabel(label)
            lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
            phys_layout.addWidget(lbl, i, 0)
            self.inputs[label] = QLineEdit(default)
            self.inputs[label].setValidator(QDoubleValidator(-1000.0, 10000.0, 2))
            phys_layout.addWidget(self.inputs[label], i, 1)

        for i in range(len(phys_fields)):
            phys_layout.setRowStretch(i, 1)
        phys_group.setLayout(phys_layout)
        left_layout.addWidget(phys_group)

        # Группа 2: Компонентный состав
        comp_group = QGroupBox("Компонентный состав")
        comp_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 12pt; }")
        comp_layout = QGridLayout()
        comp_layout.setVerticalSpacing(0)

        comp_fields = [
            ('Парафины, %', '6.0'),
            ('Асфальтены, %', '4.0'),
            ('Смолы, %', '8.0'),
            ('С/А', '2.0')
        ]

        for i, (label, default) in enumerate(comp_fields):
            lbl = QLabel(label)
            lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
            comp_layout.addWidget(lbl, i, 0)
            self.inputs[label] = QLineEdit(default)
            self.inputs[label].setValidator(QDoubleValidator(0.0, 100.0, 2))
            comp_layout.addWidget(self.inputs[label], i, 1)

        for i in range(len(comp_fields)):
            comp_layout.setRowStretch(i, 1)
            comp_layout.setRowMinimumHeight(i, 45)
        comp_group.setLayout(comp_layout)
        left_layout.addWidget(comp_group)

        # Группа 3: Реологические параметры
        rheo_group = QGroupBox("Реологические параметры")
        rheo_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 12pt; }")
        rheo_layout = QGridLayout()
        rheo_layout.setVerticalSpacing(8)

        lbl = QLabel("Скорость сдвига, 1/с")
        lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        rheo_layout.addWidget(lbl, 0, 0)
        self.inputs['Скорость сдвига, 1/с'] = QLineEdit('10.0')
        self.inputs['Скорость сдвига, 1/с'].setValidator(QDoubleValidator(0.0, 10000.0, 2))
        rheo_layout.addWidget(self.inputs['Скорость сдвига, 1/с'], 0, 1)

        rheo_layout.addWidget(QLabel("Тип вязкости"), 1, 0)
        self.comboboxes['Тип вязкости'] = QComboBox()
        self.comboboxes['Тип вязкости'].addItems(['равновесная', 'кажущаяся'])
        rheo_layout.addWidget(self.comboboxes['Тип вязкости'], 1, 1)

        rheo_layout.addWidget(QLabel("Ньютоновская?"), 2, 0)
        self.comboboxes['Ньютоновская?'] = QComboBox()
        self.comboboxes['Ньютоновская?'].addItems(['Да', 'Нет'])
        rheo_layout.addWidget(self.comboboxes['Ньютоновская?'], 2, 1)

        for i in range(3):
            rheo_layout.setRowStretch(i, 1)
        rheo_group.setLayout(rheo_layout)
        left_layout.addWidget(rheo_group)

        # Группа 4: Температурные параметры
        temp_group = QGroupBox("Температурные параметры")
        temp_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 12pt; }")
        temp_layout = QGridLayout()
        temp_layout.setVerticalSpacing(0)

        temp_fields = [
            ('WAT, °C', '32.0'),
            ('PP, °C', '5.0'),
            ('Точка гелеобр., °C', '8.0'),
            ('Предел текучести, Па', '50.0')
        ]

        for i, (label, default) in enumerate(temp_fields):
            lbl = QLabel(label)
            lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
            temp_layout.addWidget(lbl, i, 0)
            self.inputs[label] = QLineEdit(default)
            self.inputs[label].setValidator(QDoubleValidator(-100.0, 200.0, 2))
            temp_layout.addWidget(self.inputs[label], i, 1)

        for i in range(len(temp_fields)):
            temp_layout.setRowStretch(i, 1)
        temp_group.setLayout(temp_layout)
        left_layout.addWidget(temp_group)

        # Группа 5: Дополнительные параметры
        extra_group = QGroupBox("Дополнительные параметры")
        extra_group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 12pt; }")
        extra_layout = QGridLayout()
        extra_layout.setVerticalSpacing(8)

        extra_fields = [
            ('Обводненность, %', '5.0'),
            ('ИСУ', '1.5'),
            ('NPF', '1.9')
        ]

        for i, (label, default) in enumerate(extra_fields):
            lbl = QLabel(label)
            lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
            extra_layout.addWidget(lbl, i, 0)
            self.inputs[label] = QLineEdit(default)
            self.inputs[label].setValidator(QDoubleValidator(0.0, 100.0, 2))
            extra_layout.addWidget(self.inputs[label], i, 1)

        for i in range(len(extra_fields)):
            extra_layout.setRowStretch(i, 1)
        extra_group.setLayout(extra_layout)
        left_layout.addWidget(extra_group)

        # Настраиваем растяжение групп
        for group in [phys_group, comp_group, rheo_group, temp_group, extra_group]:
            group.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        left_layout.setStretchFactor(phys_group, 2)
        left_layout.setStretchFactor(comp_group, 3)
        left_layout.setStretchFactor(rheo_group, 2)
        left_layout.setStretchFactor(temp_group, 3)
        left_layout.setStretchFactor(extra_group, 2)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.example_btn = QPushButton("📋 Заполнить пример")
        self.example_btn.setStyleSheet("background-color: #3498db; color: white; padding: 10px; font-weight: bold; font-size: 12pt; border-radius: 5px;")
        self.example_btn.clicked.connect(self.fill_example)

        self.calc_btn = QPushButton("🔍 Рассчитать")
        self.calc_btn.setStyleSheet("background-color: #2ecc71; color: white; padding: 10px; font-weight: bold; font-size: 12pt; border-radius: 5px;")
        self.calc_btn.clicked.connect(self.calculate)
        self.calc_btn.setEnabled(False)

        btn_layout.addWidget(self.example_btn)
        btn_layout.addWidget(self.calc_btn)
        left_layout.addLayout(btn_layout)

        # Статус моделей
        self.model_status = QLabel("Загрузка моделей...")
        self.model_status.setStyleSheet("color: gray; font-size: 10pt; padding: 5px;")
        left_layout.addWidget(self.model_status)

        # ========== ПРАВАЯ ПАНЕЛЬ ==========
        right_panel = QWidget()
        right_panel.setMinimumWidth(600)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(15)

        # Заголовок
        results_title = QLabel("Результаты анализа")
        results_title.setStyleSheet("font-size: 18pt; font-weight: bold; color: #3498db; margin: 5px;")
        right_layout.addWidget(results_title)

        # Карточка вязкости
        viscosity_card = QFrame()
        viscosity_card.setFrameShape(QFrame.Shape.StyledPanel)
        viscosity_card.setStyleSheet("QFrame { background-color: #2c3e50; border-radius: 10px; padding: 15px; }")
        viscosity_layout = QVBoxLayout(viscosity_card)

        viscosity_layout.addWidget(QLabel("📊 Вязкость"))
        vis_widget = QWidget()
        vis_layout = QHBoxLayout(vis_widget)
        vis_layout.setContentsMargins(0, 0, 0, 0)

        self.viscosity_value = QLabel("—")
        self.viscosity_value.setStyleSheet("font-size: 36pt; font-weight: bold; color: #3498db; padding: 0 0 5 0")
        self.viscosity_unit = QLabel("мПа·с")
        self.viscosity_unit.setStyleSheet("font-size: 16pt; color: #7f8c8d; margin-left: 10px;")

        vis_layout.addWidget(self.viscosity_value)
        vis_layout.addWidget(self.viscosity_unit)
        vis_layout.addStretch()
        viscosity_layout.addWidget(vis_widget)
        right_layout.addWidget(viscosity_card)

        # Карточка риска
        risk_card = QFrame()
        risk_card.setFrameShape(QFrame.Shape.StyledPanel)
        risk_card.setStyleSheet("QFrame { background-color: #2c3e50; border-radius: 10px; padding: 15px; }")
        risk_layout = QVBoxLayout(risk_card)

        risk_layout.addWidget(QLabel("⚠️ Уровень риска АСПО"))
        self.risk_value = QLabel("—")
        self.risk_value.setStyleSheet("font-size: 28pt; font-weight: bold; padding: 0 0 7px 0;")
        risk_layout.addWidget(self.risk_value)
        right_layout.addWidget(risk_card)

        # Карточка типа отложений
        deposit_card = QFrame()
        deposit_card.setFrameShape(QFrame.Shape.StyledPanel)
        deposit_card.setStyleSheet("QFrame { background-color: #2c3e50; border-radius: 10px; padding: 15px; }")
        deposit_layout = QVBoxLayout(deposit_card)

        label = QLabel("🛢️ Тип отложений")
        label.setStyleSheet("padding: 5px 0;")
        deposit_layout.addWidget(label)
        self.deposit_value = QLabel("—")
        self.deposit_value.setStyleSheet("font-size: 24pt; font-weight: bold; color: #e67e22; padding: 5px 0px 8px 0px;")
        self.deposit_value.setWordWrap(True)
        deposit_layout.addWidget(self.deposit_value)

        self.deposit_rule = QLabel("")
        self.deposit_rule.setStyleSheet("color: #95a5a6; font-size: 11pt; padding: 5px 0;")
        self.deposit_rule.setWordWrap(True)
        deposit_layout.addWidget(self.deposit_rule)
        right_layout.addWidget(deposit_card)

        # Карточка рекомендаций
        rec_card = QFrame()
        rec_card.setFrameShape(QFrame.Shape.StyledPanel)
        rec_card.setStyleSheet("QFrame { background-color: #2c3e50; border-radius: 10px; padding: 15px; }")
        rec_layout = QVBoxLayout(rec_card)

        rec_layout.addWidget(QLabel("💡 Рекомендации"))
        self.recommendation = QLabel("—")
        self.recommendation.setWordWrap(True)
        self.recommendation.setStyleSheet("font-size: 14pt; padding: 5px;")
        rec_layout.addWidget(self.recommendation)
        right_layout.addWidget(rec_card)

        right_layout.addStretch()

        # Добавляем панели
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel, 1)

        self.statusBar().showMessage('Готов к работе')
        self.statusBar().setStyleSheet("color: #7f8c8d;")

    def load_models(self):
        """Загрузка моделей"""
        try:
            self.viscosity_model = joblib.load('viscosity_model.pkl')
            self.risk_model = joblib.load('risk_model.pkl')
            self.model_status.setText("✅ Модели загружены успешно")
            self.model_status.setStyleSheet("color: #2ecc71; font-size: 10pt; padding: 5px;")
            self.calc_btn.setEnabled(True)
        except Exception as e:
            self.model_status.setText(f"❌ Ошибка загрузки: {str(e)}")
            self.model_status.setStyleSheet("color: #e74c3c; font-size: 10pt; padding: 5px;")
            self.calc_btn.setEnabled(False)

    def fill_example(self):
        """Заполнение примером"""
        scenario, ok = QInputDialog.getItem(
            self, "Выбор примера", "Выберите тип нефти:",
            list(SCENARIOS.keys()), 0, False
        )

        if ok and scenario:
            data = SCENARIOS[scenario]
            for model_label, value in data.items():
                if model_label in self.reverse_mapping:
                    interface_label = self.reverse_mapping[model_label]
                    if interface_label in self.inputs:
                        self.inputs[interface_label].setText(str(value))
                    elif interface_label in self.comboboxes:
                        index = self.comboboxes[interface_label].findText(str(value))
                        if index >= 0:
                            self.comboboxes[interface_label].setCurrentIndex(index)
            self.statusBar().showMessage(f'✅ Загружен пример: {scenario}', 3000)

    def get_input_data(self):
        """Сбор данных"""
        data = {}
        for interface_label, field in self.inputs.items():
            try:
                model_label = self.field_mapping.get(interface_label, interface_label)
                data[model_label] = float(field.text()) if field.text() else 0.0
            except:
                data[model_label] = 0.0
        for interface_label, cb in self.comboboxes.items():
            model_label = self.field_mapping.get(interface_label, interface_label)
            data[model_label] = cb.currentText()
        return data

    def determine_deposit_type(self, row):
        """Определение типа отложений по правилам с пояснением"""
        t = row['Температура, t']
        wat = row['WAT, °C (Температура начала кристаллизации парафинов)']
        paraffins = row['Содержание парафинов, %']
        asphaltenes = row['Содержание асфальтенов, %']
        resins = row['Содержание смол, %']

        # АСПО (комплексные) - основной тип для тяжелой нефти
        if (paraffins > 3 and asphaltenes > 3 and resins > 5) or (asphaltenes + resins > 15):
            return 'АСПО (комплексные)', f"парафины {paraffins:.1f}%, асфальтены {asphaltenes:.1f}%, смолы {resins:.1f}%"

        # Парафины
        if t < wat and paraffins > 8:
            return 'Парафины', f"t ({t:.1f}°C) < WAT ({wat:.1f}°C) и парафины {paraffins:.1f}% > 8%"

        # Асфальто-смолистые
        if asphaltenes > 5 and resins > 8:
            return 'Асфальто-смолистые', f"асфальтены {asphaltenes:.1f}% > 5%, смолы {resins:.1f}% > 8%"

        # Парафиново-асфальтеновые
        if paraffins > 4 and asphaltenes > 4:
            return 'Парафиново-асфальтеновые', f"парафины {paraffins:.1f}% > 4%, асфальтены {asphaltenes:.1f}% > 4%"

        # Асфальтеновые
        if asphaltenes > 8:
            return 'Асфальтеновые', f"асфальтены {asphaltenes:.1f}% > 8%"

        # Смолистые
        if resins > 10:
            return 'Смолистые', f"смолы {resins:.1f}% > 10%"

        # Если риск высокий, но ничего не подошло - по максимальному компоненту
        components = {'Парафины': paraffins, 'Асфальтены': asphaltenes, 'Смолы': resins}
        max_component = max(components, key=components.get)

        if components[max_component] > 5:
            return max_component, f"преобладает {max_component.lower()} ({components[max_component]:.1f}%)"

        return 'Не определено', "ни одно правило не выполнено"

    def get_recommendation(self, risk_level_text, deposit_type):
        """Рекомендации"""
        if risk_level_text == 'Очень низкий':
            return "✅ Режим штатный, мониторинг стандартный"
        elif risk_level_text == 'Низкий':
            return "ℹ️ Контроль параметров, профилактический осмотр"
        elif risk_level_text == 'Средний':
            if 'Парафин' in deposit_type:
                return "⚠️ Повысить температуру транспортировки, профилактическая обработка"
            elif 'Асфальт' in deposit_type or 'смол' in deposit_type.lower() or 'АСПО' in deposit_type:
                return "⚠️ Ввести ингибиторы АСПО, контролировать состав"
            else:
                return "⚠️ Усилить контроль параметров"
        elif risk_level_text == 'Высокий':
            if 'Парафин' in deposit_type:
                return "🔴 Активировать систему подогрева, увеличить подачу депрессорных присадок"
            elif 'Асфальт' in deposit_type or 'смол' in deposit_type.lower() or 'АСПО' in deposit_type:
                return "🔴 Увеличить дозировку ингибиторов, подготовить растворители для промывки"
            else:
                return "🔴 Подготовить план профилактических работ"
        elif risk_level_text == 'Очень высокий':
            if 'Парафин' in deposit_type:
                return "🚨 КРИТИЧЕСКОЕ СОСТОЯНИЕ! Максимальный подогрев, увеличить скорость потока, при неэффективности - остановка на очистку"
            elif 'Асфальт' in deposit_type or 'смол' in deposit_type.lower() or 'АСПО' in deposit_type:
                return "🚨 КРИТИЧЕСКОЕ СОСТОЯНИЕ! Закачка растворителей, максимальная дозировка ингибиторов, при неэффективности - остановка"
            else:
                return "🚨 КРИТИЧЕСКОЕ СОСТОЯНИЕ! Комплекс мер: подогрев + химия, при неэффективности - остановка"
        return "Данных недостаточно"

    def calculate(self):
        """Расчет"""
        if not self.viscosity_model or not self.risk_model:
            QMessageBox.warning(self, 'Ошибка', 'Модели не загружены')
            return

        try:
            input_data = self.get_input_data()
            df_input = pd.DataFrame([input_data])

            log_viscosity = self.viscosity_model.predict(df_input)[0]
            viscosity = np.expm1(log_viscosity)
            self.viscosity_value.setText(f"{viscosity:.2f}")

            df_input['Вязкость, мПа*с'] = viscosity

            # ИСПРАВЛЕНО: получаем класс через вероятности
            risk_proba = self.risk_model.predict_proba(df_input)[0]
            risk_class = np.argmax(risk_proba)
            risk_text = RISK_MAPPING.get(risk_class, 'Неизвестно')

            self.risk_value.setText(risk_text)
            self.risk_value.setStyleSheet(f"font-size: 28pt; font-weight: bold; color: {RISK_COLORS.get(risk_text, 'white')};")

            deposit_type, rule = self.determine_deposit_type(input_data)
            self.deposit_value.setText(deposit_type)
            self.deposit_rule.setText(f"📌 {rule}")

            recommendation = self.get_recommendation(risk_text, deposit_type)
            self.recommendation.setText(recommendation)

            self.statusBar().showMessage('✅ Расчет выполнен успешно', 3000)

        except Exception as e:
            QMessageBox.critical(self, 'Ошибка расчета', str(e))
            self.statusBar().showMessage('❌ Ошибка расчета', 3000)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    dark_palette = QPalette()
    dark_palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
    dark_palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Base, QColor(25, 25, 25))
    dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(53, 53, 53))
    dark_palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.black)
    dark_palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
    dark_palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
    dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(142, 45, 197).lighter())
    dark_palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
    app.setPalette(dark_palette)

    window = OilMonitorApp()
    window.show()
    sys.exit(app.exec())