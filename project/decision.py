RISK_TEXT = {
    0: "Очень низкий",
    1: "Низкий",
    2: "Средний",
    3: "Высокий",
    4: "Очень высокий"
}


def get_recommendations(viscosity, risk, temp, pressure):
    recs = []

    if viscosity > 80:
        recs += [
            "Повысить температуру нефти",
            "Включить подогрев",
            "Добавить депрессорные присадки"
        ]

    if risk >= 3:
        recs.append("Высокий риск АСПО — применить ингибиторы")

    if temp < 30:
        recs.append("Температура ниже оптимальной")

    if pressure < 1:
        recs.append("Проверить давление")

    if not recs:
        recs.append("Система работает стабильно")

    return recs