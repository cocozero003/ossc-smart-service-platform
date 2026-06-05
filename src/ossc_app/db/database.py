import hashlib
import sqlite3
from pathlib import Path

from ossc_app.core.config import BASE_DIR, settings


DB_PATH = BASE_DIR / "ossc.db"


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS service_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS service_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            estimated_duration INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES service_categories(id)
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            type_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            channel TEXT,
            notes TEXT,
            booking_code TEXT NOT NULL UNIQUE,
            screening_response TEXT,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'CONFIRMED',
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (category_id) REFERENCES service_categories(id),
            FOREIGN KEY (type_id) REFERENCES service_types(id)
        );
    """)

    conn.commit()
    seed_data(conn)
    conn.close()


def seed_data(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()

    cur.execute("SELECT id FROM users WHERE is_admin = 1 LIMIT 1")
    if not cur.fetchone():
        password_hash = hashlib.sha256(settings.default_admin_password.encode()).hexdigest()
        cur.execute(
            "INSERT INTO users (full_name, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
            ("Administrator", settings.default_admin_email, password_hash, 1),
        )

    cur.execute("SELECT COUNT(*) AS count FROM service_categories")
    if cur.fetchone()["count"] == 0:
        categories = [
            ("ยา", "บริการเกี่ยวกับยา"),
            ("อาหาร", "บริการเกี่ยวกับอาหาร"),
            ("เครื่องสำอาง", "บริการเกี่ยวกับเครื่องสำอาง"),
            ("เครื่องมือแพทย์", "บริการเกี่ยวกับเครื่องมือแพทย์"),
            ("สมุนไพร", "บริการเกี่ยวกับสมุนไพร"),
            ("ผลิตภัณฑ์สุขภาพนวัตกรรม", "บริการให้คำปรึกษาผลิตภัณฑ์สุขภาพนวัตกรรม"),
        ]
        cur.executemany(
            "INSERT INTO service_categories (name, description) VALUES (?, ?)",
            categories,
        )

    cur.execute("SELECT COUNT(*) AS count FROM service_types")
    if cur.fetchone()["count"] == 0:
        cur.execute("SELECT id, name FROM service_categories")
        id_map = {row["name"]: row["id"] for row in cur.fetchall()}
        service_types = [
            (id_map["ยา"], "ขอคำปรึกษาด้านทะเบียนยา", 20),
            (id_map["อาหาร"], "ขอคำปรึกษาด้านอาหาร", 20),
            (id_map["เครื่องสำอาง"], "ขอคำปรึกษาด้านเครื่องสำอาง", 20),
            (id_map["เครื่องมือแพทย์"], "ขอคำปรึกษาด้านเครื่องมือแพทย์", 20),
            (id_map["สมุนไพร"], "ขอคำปรึกษาด้านสมุนไพร", 20),
            (id_map["ผลิตภัณฑ์สุขภาพนวัตกรรม"], "Regulatory pathway consultation", 30),
        ]
        cur.executemany(
            "INSERT INTO service_types (category_id, name, estimated_duration) VALUES (?, ?, ?)",
            service_types,
        )

    conn.commit()
