"""Configuración leída del archivo .env."""
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

CARPETA_BACKEND = Path(__file__).resolve().parents[2]


class Ajustes(BaseSettings):
    model_config = SettingsConfigDict(env_file=CARPETA_BACKEND / ".env", extra="ignore")

    database_url: str
    secret_key: str = Field(min_length=32)
    frontend_url: str = "http://localhost:4200"
    minutos_token: int = 60
    carpeta_fotos: Path = CARPETA_BACKEND / "uploads"


ajustes = Ajustes()
