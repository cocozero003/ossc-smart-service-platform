import hashlib

from ossc_app.core.config import settings
from ossc_app.db.database import get_db, init_db


def main():
    init_db()
    conn = get_db()
    cur = conn.cursor()
    password_hash = hashlib.sha256(settings.default_admin_password.encode()).hexdigest()
    cur.execute(
        "INSERT OR IGNORE INTO users (full_name, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
        ("Administrator", settings.default_admin_email, password_hash, 1),
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()
