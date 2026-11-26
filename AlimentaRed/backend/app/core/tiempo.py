"""Fecha y hora de Perú. En la base se guardan sin zona horaria."""
from datetime import date, datetime
from zoneinfo import ZoneInfo

LIMA = ZoneInfo("America/Lima")


def ahora() -> datetime:
    return datetime.now(LIMA).replace(tzinfo=None)


def hoy() -> date:
    return ahora().date()
