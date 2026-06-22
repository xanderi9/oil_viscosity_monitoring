import random
from datetime import datetime


SECTIONS = [
    "0-50",
    "50-100",
    "100-150",
    "150-200",
    "200-250",
    "250-300",
    "300-350",
    "350-400",
    "400-450",
    "450-500"
]


def get_data(section):

    now = datetime.now()

    interval_key = (
        f"{now.year}_{now.month}_{now.day}_"
        f"{now.hour}_{now.minute // 5}"
    )

    rnd = random.Random(f"{section}_{interval_key}")

    state = rnd.choice([
        "normal",
        "normal",
        "normal",
        "warning",
        "warning",
        "critical"
    ])

    temperature = rnd.uniform(5, 28)
    pressure = rnd.uniform(1.2, 3.5)

    density = rnd.uniform(890, 980)

    paraffin = rnd.uniform(5, 18)
    asphaltenes = rnd.uniform(3, 12)
    resins = rnd.uniform(10, 25)

    water = rnd.uniform(2, 20)

    shear_rate = rnd.uniform(3, 15)

    wat = rnd.uniform(35, 60)
    pour_point = rnd.uniform(10, 30)
    gel_point = rnd.uniform(12, 35)

    yield_stress = rnd.uniform(80, 300)

    isu = rnd.uniform(2.0, 6.0)
    npf = rnd.uniform(2.0, 6.0)

    if state == "normal":
        viscosity_base = rnd.uniform(100, 500)

    elif state == "warning":

        temperature -= rnd.uniform(5, 10)
        pressure -= rnd.uniform(0.2, 0.8)

        paraffin += rnd.uniform(3, 8)
        asphaltenes += rnd.uniform(2, 6)
        resins += rnd.uniform(2, 6)

        water += rnd.uniform(2, 8)

        yield_stress += rnd.uniform(50, 150)

        viscosity_base = rnd.uniform(500, 1500)

    else:

        temperature -= rnd.uniform(10, 20)
        pressure -= rnd.uniform(0.5, 1.5)

        paraffin += rnd.uniform(8, 15)
        asphaltenes += rnd.uniform(5, 10)
        resins += rnd.uniform(5, 12)

        water += rnd.uniform(5, 15)

        yield_stress += rnd.uniform(150, 400)

        viscosity_base = rnd.uniform(1500, 4000)

    pressure = max(pressure, 0.4)
    temperature = max(temperature, -10)

    data = {
        'Плотность, кг/м³': round(density, 2),
        'Температура, t': round(temperature, 2),
        'Давление, Мпа': round(pressure, 2),

        'Содержание парафинов, %': round(paraffin, 2),
        'Содержание асфальтенов, %': round(asphaltenes, 2),
        'Содержание смол, %': round(resins, 2),

        'С/А': round(resins / max(asphaltenes, 0.1), 2),

        'Скорость сдвига, 1/с': round(shear_rate, 2),

        'Тип вязкости (равновесная / кажущаяся)': 'кажущаяся'
        if viscosity_base > 1000 else 'равновесная',

        'Ньютоновская жидкость?': 'Нет',

        'WAT, °C (Температура начала кристаллизации парафинов)': round(wat, 2),

        'PP, Pour Point (Температура застывания) °C': round(pour_point, 2),

        'Точка гелеобразования, °C': round(gel_point, 2),

        'Предел текучести, Па': round(yield_stress, 2),

        'обводненность': round(water, 2),
        'Обводненность, %': round(water, 2),

        'ИСУ': round(isu, 2),
        'NPF': round(npf, 2),

        'Расход': round(rnd.uniform(60, 160), 2),

        'Вязкость': round(viscosity_base, 2),

        'Сера, %': round(rnd.uniform(1.0, 6.0), 2),

        'Мех. примеси': round(rnd.uniform(0.02, 0.5), 3),

        'Хлориды': round(rnd.uniform(50, 250), 2),

        'Газ': round(rnd.uniform(0.5, 6.0), 2),

        'Кислород': round(rnd.uniform(0.01, 0.25), 3),

        'CO2': round(rnd.uniform(0.5, 5.0), 2),

        'H2S': round(rnd.uniform(0.05, 2.0), 3),

        'Азот': round(rnd.uniform(0.3, 3.0), 2),

        'Металлы': round(rnd.uniform(0.05, 1.0), 3)
    }

    return data