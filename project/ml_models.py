import joblib
import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

viscosity_model = joblib.load(
    os.path.join(MODEL_DIR, "viscosity_model.pkl")
)

risk_model = joblib.load(
    os.path.join(MODEL_DIR, "risk_model.pkl")
)

RISK_FEATURES = [
    "Плотность, кг/м³",
    "Температура, t",
    "WAT, °C (Температура начала кристаллизации парафинов)",
    "PP, Pour Point (Температура застывания) °C",
    "Точка гелеобразования, °C",
    "Предел текучести, Па",
    "обводненность",
    "Содержание парафинов, %",
    "Содержание смол, %",
    "Содержание асфальтенов, %",
    "С/А",
    "Скорость сдвига, 1/с",
    "Давление, Мпа",
    "ИСУ",
    "NPF",
    "Вязкость, мПа*с"
]


def predict(input_dict):

    df = pd.DataFrame([input_dict])

    raw_viscosity = viscosity_model.predict(df)[0]

    viscosity = float(
        np.expm1(raw_viscosity)
    )

    print("RAW =", raw_viscosity)
    print("VISCOSITY =", viscosity)

    df["Вязкость, мПа*с"] = viscosity

    risk_df = df[RISK_FEATURES]

    risk_class = int(
        risk_model.predict(risk_df)[0]
    )

    try:

        risk_proba = risk_model.predict_proba(
            risk_df
        )[0]

        print("PROBA =", risk_proba)

    except:

        pass

    print("RISK =", risk_class)

    return viscosity, risk_class