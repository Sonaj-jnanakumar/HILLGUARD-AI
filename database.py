import sqlite3

DB_NAME = "hillguard.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS villages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            rainfall REAL DEFAULT 0,
            soil_moisture REAL DEFAULT 0,
            water_level REAL DEFAULT 0,
            slope REAL DEFAULT 0,
            historical_risk REAL DEFAULT 0
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            village_id INTEGER,
            rainfall REAL,
            soil_moisture REAL,
            water_level REAL,
            slope REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(village_id) REFERENCES villages(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            village_id INTEGER,
            risk_score REAL,
            risk_level TEXT,
            landslide_score REAL,
            landslide_level TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(village_id) REFERENCES villages(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            village_id INTEGER,
            level TEXT,
            message TEXT,
            action TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(village_id) REFERENCES villages(id)
        )
    """)

    villages = [
        ("Cherrapunji", 25.30, 91.72, 130, 85, 4.3, 42, 90),
        ("Mawsynram", 25.29, 91.58, 145, 92, 4.7, 48, 95),
        ("Sikkim Valley", 27.33, 88.61, 95, 78, 3.5, 38, 75),
        ("Darjeeling", 27.04, 88.26, 70, 65, 2.8, 35, 60),
        ("Itanagar", 27.08, 93.62, 55, 60, 2.1, 30, 50),
        ("Kullu", 31.96, 77.10, 80, 75, 3.2, 45, 70),
        ("Gangtok", 27.33, 88.61, 45, 50, 1.8, 35, 55),
        ("Tawang", 27.59, 91.86, 65, 70, 2.5, 50, 70)
    ]

    for village in villages:
        conn.execute("""
            INSERT OR IGNORE INTO villages
            (name, latitude, longitude, rainfall,
             soil_moisture, water_level, slope, historical_risk)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, village)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")