import os
from datetime import datetime
from zoneinfo import ZoneInfo

import psycopg2


def connect_db():
    return psycopg2.connect(os.getenv("DATABASE_URL"))


def current_timestamp() -> datetime:
    # As colunas são TIMESTAMP sem fuso horário: armazene a hora local de São Paulo
    # como valor ingênuo; caso contrário, o Postgres converte datetimes conscientes
    # para o fuso do servidor (UTC).
    return datetime.now(tz=ZoneInfo("America/Sao_Paulo")).replace(tzinfo=None)
