import os
from dataclasses import dataclass
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from src.config import load_yaml


@dataclass(frozen=True)
class MySQLConfig:
    dialect: str
    host: str
    port: int
    user: str
    password: str
    database: str


def _read_required_env(name: str) -> str:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def load_mysql_config() -> MySQLConfig:
    load_dotenv()
    settings = load_yaml("config/settings.yaml")
    database_settings = settings["database"]
    env_names = database_settings["env"]

    return MySQLConfig(
        dialect=database_settings["dialect"],
        host=_read_required_env(env_names["host"]),
        port=int(_read_required_env(env_names["port"])),
        user=_read_required_env(env_names["user"]),
        password=_read_required_env(env_names["password"]),
        database=_read_required_env(env_names["database"]),
    )


def build_mysql_url(config: MySQLConfig) -> str:
    user = quote_plus(config.user)
    password = quote_plus(config.password)
    host = config.host
    port = config.port
    database = quote_plus(config.database)
    return f"{config.dialect}://{user}:{password}@{host}:{port}/{database}"


def create_mysql_engine() -> Engine:
    config = load_mysql_config()
    return create_engine(build_mysql_url(config), pool_pre_ping=True)

