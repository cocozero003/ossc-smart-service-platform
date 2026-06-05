import os
import random
import string
from datetime import datetime, timedelta

import qrcode

from ossc_app.core.config import settings
from ossc_app.db.database import get_db


def generate_booking_code() -> str:
    conn = get_db()
    cur = conn.cursor()
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
        cur.execute("SELECT id FROM appointments WHERE booking_code = ?", (code,))
        if not cur.fetchone():
            conn.close()
            return code


def create_qr(code: str) -> str:
    settings.qr_dir.mkdir(parents=True, exist_ok=True)
    img = qrcode.make(code)
    img_path = settings.qr_dir / f"{code}.png"
    img.save(img_path)
    return str(img_path)


def generate_available_slots(date_str: str, duration: int):
    start_datetime = datetime.strptime(f"{date_str} 09:00", "%Y-%m-%d %H:%M")
    end_datetime = datetime.strptime(f"{date_str} 16:00", "%Y-%m-%d %H:%M")
    slots = []

    conn = get_db()
    cur = conn.cursor()

    while start_datetime + timedelta(minutes=duration) <= end_datetime:
        start_time = start_datetime.strftime("%H:%M")
        end_time = (start_datetime + timedelta(minutes=duration)).strftime("%H:%M")

        cur.execute(
            """
            SELECT COUNT(*) AS count FROM appointments
            WHERE date = ? AND start_time = ?
            """,
            (date_str, start_time),
        )
        count = cur.fetchone()["count"]
        if count < 3:
            slots.append((start_time, end_time))

        start_datetime += timedelta(minutes=duration)

    conn.close()
    return slots
