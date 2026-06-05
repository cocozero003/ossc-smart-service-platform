from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    app_name: str = "OSSC Smart Service Platform"
    app_env: str = "development"
    database_url: str = f"sqlite:///{BASE_DIR / 'ossc.db'}"
    qr_dir: Path = BASE_DIR / "static" / "qr"
    default_admin_email: str = "admin@example.com"
    default_admin_password: str = "admin"
    session_cookie_name: str = "user_id"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
