import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


def str_to_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    value = value.strip().lower()
    return value in ("1", "true", "yes", "on")


def resolve_sqlite_uri(db_value: str) -> tuple[str, str]:
    db_file = Path(db_value)
    if not db_file.is_absolute():
        db_file = BASE_DIR / db_file
    db_file.parent.mkdir(parents=True, exist_ok=True)
    return str(db_file), f"sqlite:///{db_file.as_posix()}"


class Config:
    DEBUG = str_to_bool(os.environ.get("APP_DEBUG"), default=False)

    db_path = os.environ.get("RECIPE_DB_PATH")
    if not db_path:
        raise RuntimeError("RECIPE_DB_PATH is required but not set")

    DATABASE, SQLALCHEMY_DATABASE_URI = resolve_sqlite_uri(db_path)


class DevelopmentConfig(Config):
    pass


class ProductionConfig(Config):
    pass


class TestingConfig(Config):
    TESTING = True
    DATABASE, SQLALCHEMY_DATABASE_URI = resolve_sqlite_uri("test_recipes.db")
    
