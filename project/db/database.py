import sqlite3
from datetime import datetime

DB_NAME = "pipeline.db"


def connect():
    return sqlite3.connect(DB_NAME)


# =========================
# INIT
# =========================
def init_db():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS measurements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        site_id INTEGER,
        timestamp TEXT,

        temperature REAL,
        pressure REAL,
        flow REAL,
        density REAL,
        viscosity_input REAL,
        paraffin REAL,
        water REAL,
        sulfur REAL,
        mechanical REAL,
        chloride REAL,
        gas REAL,
        oxygen REAL,
        co2 REAL,
        h2s REAL,
        nitrogen REAL,
        metals REAL,

        viscosity REAL,
        risk INTEGER,
        recommendations TEXT
    )
    """)

    conn.commit()

    for i in range(10):
        add_site(f"{i * 50}-{(i + 1) * 50}")

    conn.close()


# =========================
# SITES
# =========================
def add_site(name):
    conn = connect()
    cur = conn.cursor()

    cur.execute("INSERT OR IGNORE INTO sites (name) VALUES (?)", (name,))

    conn.commit()
    conn.close()


def get_sites():
    conn = connect()
    cur = conn.cursor()

    cur.execute("SELECT id, name FROM sites")
    rows = cur.fetchall()

    conn.close()
    return rows


# =========================
# HELP
# =========================
def extract(data, key):
    val = data.get(key, 0)
    return float(val) if val is not None and isinstance(val, (int, float)) else 0


# =========================
# SAVE
# =========================
def save_measurement(site_id, data, viscosity, risk, recommendations):
    conn = connect()
    cur = conn.cursor()

    risk = int(risk)
    viscosity = float(viscosity)

    values = [
        extract(data, 'Температура, t'),
        extract(data, 'Давление, Мпа'),
        extract(data, 'Расход'),
        extract(data, 'Плотность, кг/м³'),
        extract(data, 'Вязкость'),
        extract(data, 'Содержание парафинов, %'),
        extract(data, 'Обводненность, %'),
        extract(data, 'Сера, %'),
        extract(data, 'Мех. примеси'),
        extract(data, 'Хлориды'),
        extract(data, 'Газ'),
        extract(data, 'Кислород'),
        extract(data, 'CO2'),
        extract(data, 'H2S'),
        extract(data, 'Азот'),
        extract(data, 'Металлы')
    ]

    cur.execute("""
    INSERT INTO measurements (
        site_id, timestamp,

        temperature, pressure, flow, density,
        viscosity_input, paraffin, water, sulfur,
        mechanical, chloride, gas, oxygen,
        co2, h2s, nitrogen, metals,

        viscosity, risk, recommendations
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        site_id,
        datetime.now().isoformat(),
        *values,
        viscosity,
        risk,
        "\n".join(recommendations or [])
    ))

    conn.commit()
    conn.close()


# =========================
# HISTORY
# =========================
def get_history(section_name, limit=20):
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    SELECT m.timestamp, m.viscosity, m.risk
    FROM measurements m
    JOIN sites s ON m.site_id = s.id
    WHERE s.name = ?
    ORDER BY m.timestamp DESC
    LIMIT ?
    """, (section_name, limit))

    rows = cur.fetchall()
    conn.close()

    rows = [(t, float(v), int(r)) for t, v, r in rows]

    return rows